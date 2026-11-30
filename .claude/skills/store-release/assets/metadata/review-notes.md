# Notas para o revisor (template) — escrever em INGLÊS

Cole no campo "App Review Information > Notes" (Apple) ou "Instruções para análise" (Play).
Remova credenciais antigas antes de colar as novas — notas contraditórias causam rejeição.

---

PURPOSE
<One paragraph: what the app does, who it is for. If it handles finance or health, state explicitly that it does NOT provide investment/medical advice.>

DEMO ACCOUNTS
Account 1 (active <Plan> subscription, full access): <email> / <password>
Account 2 (NO active subscription — use this to test the purchase flow): <email> / <password>

HOW TO TEST
1. Sign in with Account 1 → full access to <main screens>.
2. Sign in with Account 2 → the app shows the subscription screen (Monthly <price> / Annual <price>). Please use a sandbox Apple ID to complete the purchase.
3. Account deletion: <Tab> > <Screen> > "Delete Account" (asks for confirmation, deletes the account and all data).
4. <Any non-obvious feature, permission prompt, or region restriction and how to reach it.>

PERMISSIONS
<Permission> — used for <feature>, requested only when the user taps <action>.

NOTES
- Backend: <region/provider>, all endpoints over HTTPS.
- Privacy policy: <url> · Terms/EULA: <url>
- <Attached demo video, if any.>
