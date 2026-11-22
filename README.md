# HUB MOD鯖 の MOD セット

MOD鯖（Minecraft Java 1.20.1 / Fabric）で使う MOD の一覧です。
[packwiz](https://packwiz.infra.link/) 形式なので、鯖も参加者も同じ MOD が自動でそろいます。

## MOD を追加・削除するとき（管理する人）
1. `mods.txt` を開いて編集する（GitHub のサイト上で鉛筆マークから編集できます）
   - 1行に `MOD名 入れる場所`（例：`sodium client`）
   - MOD名は Modrinth の URL の最後の部分（`https://modrinth.com/mod/sodium` → `sodium`）
   - 入れる場所は `both`（鯖と参加者）／`server`（鯖だけ）／`client`（参加者だけ）
2. 保存（Commit）する
3. 1〜2分で GitHub が自動で一覧を作り直します（Actions タブで確認できます）
4. MOD鯖は次に起動したときに自動で入れ替わります

## 参加者の入れ方（Prism Launcher の場合）
1. Prism Launcher で「インスタンスを追加」→ Minecraft **1.20.1**、MOD ローダーは **Fabric**
2. [packwiz-installer-bootstrap.jar](https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest) をダウンロードし、インスタンスの `.minecraft` フォルダーに入れる
3. インスタンスの「編集」→「設定」→「カスタムコマンド」→「起動前コマンド」に次を入れる
   ```
   "$INST_JAVA" -jar packwiz-installer-bootstrap.jar https://raw.githubusercontent.com/aiueo5658-prog/hub-modpack/refs/heads/main/pack.toml
   ```
4. 起動するたびに、鯖と同じ MOD が自動でそろいます
