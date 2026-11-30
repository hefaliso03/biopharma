#!/usr/bin/env python3
"""Pre-voo de conformidade de loja (Play, App Store, Microsoft Store, Mac App Store, Flathub, Snap).

Uso:
    python3 preflight.py --detect
    python3 preflight.py --target play,appstore --report
    python3 preflight.py --report --json

Codigo de saida: 1 se houver qualquer BLOQUEIO, 0 caso contrario.
Nao envia nada para lugar nenhum: so le arquivos do projeto.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

BLOCK, WARN, OK, NA, MANUAL = "BLOQUEIO", "AVISO", "OK", "N/A", "MANUAL"

# Exigencias com data, conferidas em 2026-11 nas paginas oficiais.
MIN_TARGET_SDK = 36          # Google Play, desde 2026-08-31
MIN_TARGET_SDK_WEAR_AUTO = 35
MIN_TARGET_SDK_TV_XR = 34
MIN_XCODE_MAJOR = 26         # Apple, desde 2026-04-28

SKIP_DIRS = {".git", "node_modules", "build", "dist", ".gradle", "Pods", ".dart_tool",
             "vendor", "target", ".next", "out", ".venv", "__pycache__", "Carthage"}

SENSITIVE_ANDROID_PERMS = [
    "ACCESS_BACKGROUND_LOCATION", "QUERY_ALL_PACKAGES", "READ_SMS", "RECEIVE_SMS",
    "READ_CALL_LOG", "WRITE_CALL_LOG", "MANAGE_EXTERNAL_STORAGE", "REQUEST_INSTALL_PACKAGES",
    "SYSTEM_ALERT_WINDOW", "BIND_ACCESSIBILITY_SERVICE", "AD_ID", "READ_MEDIA_VIDEO",
    "CAMERA", "RECORD_AUDIO", "READ_CONTACTS", "BODY_SENSORS", "ACTIVITY_RECOGNITION",
]

IOS_USAGE_KEYS = {
    "NSCameraUsageDescription": "camera",
    "NSMicrophoneUsageDescription": "microfone",
    "NSPhotoLibraryUsageDescription": "fotos",
    "NSLocationWhenInUseUsageDescription": "localizacao",
    "NSLocationAlwaysAndWhenInUseUsageDescription": "localizacao sempre",
    "NSContactsUsageDescription": "contatos",
    "NSUserTrackingUsageDescription": "rastreamento (ATT)",
    "NSHealthShareUsageDescription": "saude",
    "NSFaceIDUsageDescription": "Face ID",
}

results: list[dict] = []


def add(store: str, item: str, status: str, msg: str, path: str = "") -> None:
    results.append({"store": store, "item": item, "status": status, "msg": msg, "path": path})


def walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".venv")]
        for f in filenames:
            yield Path(dirpath) / f


def read(p: Path, limit: int = 400_000) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="ignore")[:limit]
    except OSError:
        return ""


def find(root: Path, names: set[str], max_hits: int = 50) -> list[Path]:
    hits = []
    for p in walk(root):
        if p.name in names:
            hits.append(p)
            if len(hits) >= max_hits:
                break
    return hits


def grep(root: Path, pattern: str, exts: tuple[str, ...]) -> list[str]:
    rx = re.compile(pattern, re.I)
    out = []
    for p in walk(root):
        if p.suffix.lower() in exts and rx.search(read(p, 200_000)):
            out.append(str(p))
            if len(out) >= 20:
                break
    return out


# --------------------------------------------------------------------------- detect
def detect(root: Path) -> dict:
    names = {p.name for p in walk(root)}
    pkg = {}
    pkg_path = root / "package.json"
    if pkg_path.exists():
        try:
            pkg = json.loads(read(pkg_path))
        except json.JSONDecodeError:
            pkg = {}
    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}

    stacks = []
    if "pubspec.yaml" in names:
        stacks.append("flutter")
    if "capacitor.config.ts" in names or "capacitor.config.json" in names or "@capacitor/core" in deps:
        stacks.append("capacitor")
    if "app.json" in names and ("expo" in deps or "eas.json" in names):
        stacks.append("expo")
    if "electron" in deps or "electron-builder" in deps or "@electron-forge/cli" in deps:
        stacks.append("electron")
    if "tauri.conf.json" in names or "Cargo.toml" in names and grep(root, r"\btauri\b", (".toml",)):
        stacks.append("tauri")
    if "AndroidManifest.xml" in names or "settings.gradle" in names or "settings.gradle.kts" in names:
        stacks.append("android")
    if any(n.endswith(".xcodeproj") or n.endswith(".xcworkspace") for n in names) or "Info.plist" in names:
        stacks.append("ios/macos")
    if "Package.appxmanifest" in names:
        stacks.append("windows-msix")
    if any(n.endswith(".csproj") or n.endswith(".sln") for n in names):
        stacks.append("dotnet")
    if "snapcraft.yaml" in names:
        stacks.append("snap")
    if any(n.endswith("metainfo.xml") or n.endswith("appdata.xml") for n in names):
        stacks.append("flatpak")
    if not stacks and ("index.html" in names or "vite.config.ts" in names):
        stacks.append("web/pwa")

    targets = set()
    if {"android", "capacitor", "expo", "flutter"} & set(stacks):
        targets.add("play")
    if {"ios/macos", "capacitor", "expo", "flutter"} & set(stacks):
        targets.add("appstore")
    if {"electron", "tauri", "windows-msix", "dotnet"} & set(stacks):
        targets |= {"msstore", "macappstore", "flathub"}
    if "snap" in stacks:
        targets.add("snap")
    if "flatpak" in stacks:
        targets.add("flathub")

    return {"stacks": stacks or ["desconhecido"], "targets": sorted(targets), "deps": sorted(deps)[:80]}


# --------------------------------------------------------------------------- checks
def check_play(root: Path) -> None:
    S = "play"
    gradles = find(root, {"build.gradle", "build.gradle.kts"})
    target_found = None
    version_code = None
    for g in gradles:
        txt = read(g)
        m = re.search(r"targetSdk(?:Version)?\s*[=\s]\s*['\"]?(\d{2})", txt)
        if m:
            target_found = max(target_found or 0, int(m.group(1)))
        m = re.search(r"versionCode\s*[=\s]\s*['\"]?(\d+)", txt)
        if m:
            version_code = m.group(1)
    if target_found is None:
        add(S, "targetSdk", WARN if not gradles else BLOCK,
            "targetSdk nao encontrado nos arquivos gradle (Expo/Flutter: conferir app.json/pubspec e o build gerado)")
    elif target_found < MIN_TARGET_SDK:
        add(S, "targetSdk", BLOCK,
            f"targetSdk={target_found}; Play exige >= {MIN_TARGET_SDK} (Android 16) desde 2026-08-31",
            str(gradles[0]) if gradles else "")
    else:
        add(S, "targetSdk", OK, f"targetSdk={target_found}")

    if version_code:
        add(S, "versionCode", OK, f"versionCode={version_code} (confirme que e maior que o ultimo enviado)")
    else:
        add(S, "versionCode", WARN, "versionCode nao localizado; deve ser estritamente crescente a cada upload")

    manifests = find(root, {"AndroidManifest.xml"})
    perms: set[str] = set()
    for m in manifests:
        perms |= set(re.findall(r"android\.permission\.([A-Z_0-9]+)", read(m)))
        perms |= set(re.findall(r"com\.google\.android\.gms\.permission\.(AD_ID)", read(m)))
    sensitive = sorted(p for p in perms if p in SENSITIVE_ANDROID_PERMS)
    if sensitive:
        add(S, "permissoes sensiveis", WARN,
            "declaracao de uso no Play Console (e, em varios casos, video) exigida para: " + ", ".join(sensitive),
            str(manifests[0]) if manifests else "")
    elif perms:
        add(S, "permissoes", OK, f"{len(perms)} permissoes, nenhuma na lista sensivel")

    # permissao declarada sem uso aparente no codigo
    unused = []
    for p in sensitive:
        token = {"CAMERA": "camera", "RECORD_AUDIO": "microphone|getUserMedia|record",
                 "ACCESS_BACKGROUND_LOCATION": "background.?location",
                 "READ_CONTACTS": "contacts"}.get(p)
        if token and not grep(root, token, (".ts", ".tsx", ".js", ".jsx", ".dart", ".kt", ".java", ".swift")):
            unused.append(p)
    if unused:
        add(S, "permissao sem uso", BLOCK,
            "declarada mas sem uso aparente no codigo (causa classica de rejeicao): " + ", ".join(unused))

    add(S, "Data Safety", MANUAL, "preencher e conferir contra o que o codigo realmente envia (ver references/google-play.md)")
    add(S, "teste fechado", MANUAL, "conta pessoal pos-13/11/2023: 12 testadores por 14 dias continuos antes da producao")
    add(S, "AAB", MANUAL, "distribuir .aab (bundleRelease), nao .apk")


def check_appstore(root: Path, mac: bool = False) -> None:
    S = "macappstore" if mac else "appstore"
    plists = [p for p in find(root, {"Info.plist"}) if "Pods" not in str(p)]
    privacy = find(root, {"PrivacyInfo.xcprivacy"})
    if privacy:
        add(S, "privacy manifest", OK, f"PrivacyInfo.xcprivacy encontrado ({privacy[0]})")
    else:
        add(S, "privacy manifest", BLOCK,
            "PrivacyInfo.xcprivacy ausente: obrigatorio desde 2024-05-01 com motivos aprovados das required reason APIs")

    if plists:
        txt = read(plists[0])
        missing_desc = []
        for key, label in IOS_USAGE_KEYS.items():
            if key in txt and not re.search(rf"<key>{key}</key>\s*<string>\s*[^<\s]", txt):
                missing_desc.append(f"{key} ({label}) vazio")
        if missing_desc:
            add(S, "usage descriptions", BLOCK, "; ".join(missing_desc), str(plists[0]))
        m = re.search(r"<key>CFBundleVersion</key>\s*<string>([^<]+)</string>", txt)
        if m:
            add(S, "build number", OK, f"CFBundleVersion={m.group(1).strip()} (deve crescer a cada upload)")
        else:
            add(S, "build number", WARN, "CFBundleVersion nao localizado no Info.plist")
    else:
        add(S, "Info.plist", WARN, "Info.plist nao encontrado (projeto gerado em build? conferir apos cap sync/eas build)")

    add(S, "Xcode/SDK", MANUAL, f"build precisa de Xcode >= {MIN_XCODE_MAJOR} e SDK da geracao 26 (desde 2026-04-28)")
    add(S, "contas de demo", MANUAL, "duas contas reais testadas: uma Premium e uma SEM assinatura (Guideline 2.1)")
    add(S, "trader status", MANUAL, "verificado em App Store Connect para distribuicao na UE")
    add(S, "classificacao etaria", MANUAL, "novas perguntas respondidas (exigido desde 2026-01-31)")
    if mac:
        add(S, "quarantine xattr", MANUAL, "rodar: xattr -cr App.app (nenhum arquivo com com.apple.quarantine)")
        add(S, "sandbox", MANUAL, "App Sandbox obrigatorio na Mac App Store; app que chama binarios externos nao cabe nela")


def check_account_and_subs(root: Path) -> None:
    code_exts = (".ts", ".tsx", ".js", ".jsx", ".dart", ".kt", ".java", ".swift", ".py", ".vue")
    has_auth = bool(grep(root, r"supabase|firebase/auth|signInWith|auth0|createUser|/login", code_exts))
    if has_auth:
        del_hits = grep(root, r"deleteAccount|delete_user|excluir.?conta|/account\b.*delete|DELETE.*account", code_exts)
        if del_hits:
            add("ambas", "exclusao de conta", OK, f"encontrado em {len(del_hits)} arquivo(s): {del_hits[0]}")
        else:
            add("ambas", "exclusao de conta", BLOCK,
                "app cria conta mas nao achei exclusao de conta no codigo (Apple 5.1.1(v) e politica do Play)")
        add("play", "link web de exclusao", MANUAL, "URL publica de solicitacao de exclusao informada no Play Console")

    subs = grep(root, r"purchases|RevenueCat|in_app_purchase|StoreKit|BillingClient|subscription", code_exts)
    if subs:
        eula = grep(root, r"apple\.com/legal/internet-services/itunes/dev/stdeula", (".md", ".txt", ".ts", ".tsx", ".json", ".html"))
        if eula:
            add("appstore", "EULA na descricao", OK, "link do EULA padrao presente no repositorio")
        else:
            add("appstore", "EULA na descricao", WARN,
                "app tem assinatura: a descricao na loja precisa do link do EULA padrao da Apple + politica de privacidade (3.1.2)")
        add("appstore", "tela de assinatura", MANUAL, "mostrar preco, duracao, renovacao automatica e links de Termos/Privacidade")
        add("appstore", "primeiro envio de assinatura", MANUAL, "app + grupo + assinaturas no MESMO envio")
        add("appstore", "sandbox de recibo", MANUAL, "backend tenta producao e, em 404, repete em api.storekit-sandbox.itunes.apple.com")

    priv = grep(root, r"privacy.?polic|politica.?de.?privacidade", (".md", ".html", ".ts", ".tsx", ".json", ".dart"))
    add("ambas", "politica de privacidade", OK if priv else BLOCK,
        "referencia encontrada no projeto" if priv else "nenhuma URL/pagina de politica de privacidade localizada")


def check_secrets(root: Path) -> None:
    gi = read(root / ".gitignore")
    risky = []
    for p in walk(root):
        if p.suffix in {".p8", ".p12", ".keystore", ".jks", ".mobileprovision"} or p.name in {"service-account.json", "key.json"}:
            risky.append(str(p.relative_to(root)))
    try:
        tracked = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True, timeout=30).stdout.split()
    except Exception:
        tracked = []
    leaked = [r for r in risky if r in tracked]
    if leaked:
        add("ambas", "segredos no git", BLOCK, "arquivos de credencial rastreados pelo git: " + ", ".join(leaked[:5]))
    elif risky:
        add("ambas", "segredos", WARN, f"{len(risky)} arquivo(s) de credencial no diretorio (nao rastreados) - confirme o .gitignore")
    else:
        add("ambas", "segredos", OK, "nenhum arquivo de credencial solto encontrado")
    if ".env" not in gi and (root / ".env").exists():
        add("ambas", ".env", BLOCK, ".env existe e nao esta no .gitignore")


def check_msstore(root: Path) -> None:
    S = "msstore"
    man = find(root, {"Package.appxmanifest"})
    if not man:
        add(S, "Package.appxmanifest", WARN, "nao encontrado; gerado no build? (electron-builder --win appx, msix:create)")
    else:
        txt = read(man[0])
        m = re.search(r'Version="(\d+)\.(\d+)\.(\d+)\.(\d+)"', txt)
        if m and m.group(4) != "0":
            add(S, "versao do pacote", BLOCK, f"4o campo da versao deve ser 0, esta {m.group(4)}", str(man[0]))
        elif m:
            add(S, "versao do pacote", OK, f"Version={'.'.join(m.groups())}")
        if "broadFileSystemAccess" in txt or "runFullTrust" in txt:
            add(S, "capacidades restritas", WARN, "runFullTrust/broadFileSystemAccess exigem justificativa no Partner Center")
    add(S, "WACK", MANUAL, "rodar Windows App Certification Kit e anexar o relatorio antes do envio")
    add(S, "identidade", MANUAL, "Identity/Publisher identicos ao nome reservado no Partner Center")


def check_flathub(root: Path) -> None:
    S = "flathub"
    meta = [p for p in walk(root) if p.name.endswith(("metainfo.xml", "appdata.xml"))]
    if not meta:
        add(S, "metainfo", BLOCK, "nenhum *.metainfo.xml encontrado (obrigatorio no Flathub)")
        return
    txt = read(meta[0])
    for tag in ("name", "summary", "description", "project_license", "content_rating", "screenshots", "releases"):
        if f"<{tag}" not in txt:
            add(S, f"metainfo <{tag}>", BLOCK, f"faltando em {meta[0].name}", str(meta[0]))
    if "<id>" in txt and not re.search(r"<id>[a-z0-9]+(\.[A-Za-z0-9-]+){2,}</id>", txt):
        add(S, "app id", WARN, "app id deve ser DNS reverso de dominio seu (com.seudominio.App)")
    add(S, "finish-args", MANUAL, "permissoes minimas; --filesystem=host amplo gera aviso de 'potentially unsafe'")


def check_snap(root: Path) -> None:
    f = root / "snapcraft.yaml"
    if not f.exists():
        for cand in find(root, {"snapcraft.yaml"}):
            f = cand
            break
    if not f.exists():
        add("snap", "snapcraft.yaml", BLOCK, "nao encontrado")
        return
    txt = read(f)
    if "confinement: classic" in txt:
        add("snap", "confinement", WARN, "classic exige pedido justificado e revisao manual; prefira strict")
    for key in ("base:", "grade:", "summary:", "description:"):
        if key not in txt:
            add("snap", f"{key[:-1]}", WARN, f"{key[:-1]} ausente em snapcraft.yaml", str(f))
    add("snap", "canal", MANUAL, "publicar em edge/beta e promover para stable so depois de instalar e testar")


# --------------------------------------------------------------------------- main
def report(as_json: bool) -> int:
    if as_json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        order = {BLOCK: 0, WARN: 1, MANUAL: 2, OK: 3, NA: 4}
        results.sort(key=lambda r: (order.get(r["status"], 9), r["store"]))
        width = max((len(r["item"]) for r in results), default=10)
        print(f"\n{'STATUS':10} {'LOJA':13} {'ITEM':{width}}  DETALHE")
        print("-" * (40 + width))
        for r in results:
            print(f"{r['status']:10} {r['store']:13} {r['item']:{width}}  {r['msg']}"
                  + (f"  [{r['path']}]" if r["path"] else ""))
        n_block = sum(1 for r in results if r["status"] == BLOCK)
        n_warn = sum(1 for r in results if r["status"] == WARN)
        n_man = sum(1 for r in results if r["status"] == MANUAL)
        print("-" * (40 + width))
        print(f"BLOQUEIO: {n_block}   AVISO: {n_warn}   MANUAL (conferir no console): {n_man}")
        if n_block:
            print("\nNAO ENVIE para revisao enquanto houver BLOQUEIO.")
    return 1 if any(r["status"] == BLOCK for r in results) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Pre-voo de conformidade de lojas de aplicativos")
    ap.add_argument("--root", default=".", help="raiz do projeto (default: diretorio atual)")
    ap.add_argument("--detect", action="store_true", help="apenas detectar stack e lojas alcancaveis")
    ap.add_argument("--target", default="auto", help="play,appstore,msstore,macappstore,flathub,snap ou auto")
    ap.add_argument("--report", action="store_true", help="imprimir relatorio")
    ap.add_argument("--json", action="store_true", help="saida em JSON")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    info = detect(root)

    if args.detect:
        out = {"root": str(root), **info}
        print(json.dumps(out, ensure_ascii=False, indent=2) if args.json else
              f"Projeto: {root}\nStacks: {', '.join(info['stacks'])}\n"
              f"Lojas alcancaveis: {', '.join(info['targets']) or 'nenhuma detectada'}")
        return 0

    targets = info["targets"] if args.target == "auto" else [t.strip() for t in args.target.split(",") if t.strip()]
    if not targets:
        print("Nenhuma loja-alvo detectada. Use --target explicitamente.", file=sys.stderr)
        return 2

    if "play" in targets:
        check_play(root)
    if "appstore" in targets:
        check_appstore(root)
    if "macappstore" in targets:
        check_appstore(root, mac=True)
    if "msstore" in targets:
        check_msstore(root)
    if "flathub" in targets:
        check_flathub(root)
    if "snap" in targets:
        check_snap(root)
    check_account_and_subs(root)
    check_secrets(root)

    return report(args.json)


if __name__ == "__main__":
    sys.exit(main())
