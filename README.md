# AIDE

AIコーディングエージェントと開発するリポジトリ向けのGitHubテンプレートです。
`AGENTS.md`から開発ルールを案内し、Issue・Project運用、品質、セキュリティの資料と、開発フロー・GitHub Project初期化の入口スキルを提供します。
ルールの正本は文書、工程の実行順序と参照先はスキルで管理します。

## 既存リポジトリへ導入する

Git、GitHub CLI（`gh`）、対象リポジトリ・Projectを操作できるGitHubアカウントを用意します。
主手順の`npx skills add`はgithub.comへの接続を要します。
閉域のGitHub Enterprise Serverや外部接続が制限された環境では、後述の[GitHub Enterprise・閉域環境での導入](#github-enterprise閉域環境での導入)を使ってください。
導入先リポジトリのルートでスキルを追加します。
インストール先を聞かれたらプロジェクトを選びます。

```sh
npx skills add nekolife1984/AIDE --skill aide
```

エージェントの選択では、プロジェクトの `.agents/skills/` に配置する Codex や Cursor を少なくとも一つ選びます。
Claude Codeを使う場合は併せて選びます。
Claude Codeだけを選ぶと、`.claude/skills/` にのみコピーされることがあります。

追加後、リポジトリのルートで `SKILL.md` があることを確認します。
確認コマンドが失敗した場合はエージェントとインストール先を選び直してください。

```sh
test -f .agents/skills/aide/SKILL.md
```

[GitHub認証](#github認証とprojectの初期化)を確認し、AIエージェントに次のように依頼します。

```text
このリポジトリの .agents/skills/aide/SKILL.md を読み、aide の初期化手順を実行してください。
```

[aideスキル](.agents/skills/aide/SKILL.md)は同梱の9文書と初期化手順・両テンプレートの配置を確認し、承認後に未作成の `AGENTS.md` と中立な `.agents/project.json` を生成します。
既存の案内に不足があれば統合案を提示して確認を待ちます。
共有 `.gitignore` でローカルProject設定が実際に無視されるか確認し、不足時は追加案への明示承認を求めます。
Projectの保存方式とGitHubへの変更計画も承認後に反映します。

## GitHub認証とProjectの初期化

未認証の場合は、ブラウザーでGitHubにログインし、Project操作に必要な`project` scopeを付けます。
GitHub Enterpriseでは、認証・Project操作を同じホストに固定するため、先に`GH_HOST`を設定してください。

GitHub Enterpriseを使う場合は、以下のようにホスト名を指定します。
以降の`gh`コマンドでも`GH_HOST`を維持し、Repositoryの`origin`およびProject URLのホストが一致することを確認してください。
不一致または認証不足の場合は操作を停止します。

```sh
export GH_HOST=github.example.com
gh auth login --web --hostname "$GH_HOST" --scopes project
gh auth status --hostname "$GH_HOST"
# すでに認証済みでproject scopeが不足している場合のみ実行
gh auth refresh --hostname "$GH_HOST" --scopes project
```

GitHub.comを使う場合のみ、`github.com`を指定して認証してください。
認証後はscopeを確認し、すでに認証済みで`project` scopeが不足する場合だけ追加します。

```sh
gh auth login --web --hostname github.com --scopes project
gh auth status --hostname github.com
# すでに認証済みでproject scopeが不足している場合のみ実行
gh auth refresh --hostname github.com --scopes project
```

詳細：[初回認証（`gh auth login`）](https://cli.github.com/manual/gh_auth_login)、[認証状態の確認（`gh auth status`）](https://cli.github.com/manual/gh_auth_status)、[scopeの追加（`gh auth refresh`）](https://cli.github.com/manual/gh_auth_refresh)、[GitHub CLIのProject操作と必要なscope](https://cli.github.com/manual/gh_project)。

初期化で確定したホストはProject設定の`host`へ記録されます。
GitHub.com利用時も`github.com`を明示記録し、未記録をGitHub.comとはみなしません。
日常作業では設定解決が記録値と`origin`・`GH_HOST`・Project URLのホストを照合し、不一致ならGitHubへの読み書きをせず停止します。
`host`欄のない既存設定は旧形式として読み込み、`origin`のホストで照合します。
次回の初期化・照合で`host`を記録する形へ更新してください。

AIエージェントにGitHub Projectの初期化を依頼し、提示された変更計画を確認してから承認します。
候補や状態が曖昧な場合は変更せず停止します。
手順と安全境界は[初期化手順](.agents/skills/aide/references/init.md)を参照してください。

## GitHub Enterprise・閉域環境での導入

GitHub Enterprise Serverでは、Projects v2が使える版を前提とします。
新しいProjectsはGitHub Enterprise Server 3.8でbetaとして提供が始まったため、3.8以降を下限とし、実際にはサポート対象の版を使ってください。
`gh` CLIは`gh project`コマンドが導入された2.31.0以降、必要なscopeはProject操作のための`project`です。
対象Repository・Projectへのアクセス権も別途必要です。

閉域環境ではgithub.comへ接続できないため、次のどちらかで導入します。

- **ミラー＋インストーラー**：AIDEを自組織ホストへミラーし、ミラーからcloneしたうえで、同梱のインストーラーを直接実行します。
  ミラーのcloneには配布元のProject設定を持ち込まず、インストーラーは中立テンプレートだけを供給します。

  ```sh
  git clone https://<HOST>/<OWNER>/AIDE.git
  python3 /path/to/AIDE/scripts/aide_install.py /path/to/existing-repository --dry-run
  python3 /path/to/AIDE/scripts/aide_install.py /path/to/existing-repository --apply
  ```

  Node.jsとnpmが使え、自組織ホストへ接続できる場合は、ミラーからパッケージを取得して実行することもできます。

  ```sh
  npx --yes --package=git+https://<HOST>/<OWNER>/AIDE.git aide-install /path/to/existing-repository --dry-run
  ```

- **フォルダ直接配置**：承認済みの経路（ミラーのclone、社内配布物など）で取得したaideスキルフォルダを、導入先リポジトリの `.agents/skills/aide/` へフォルダごと配置します。
  配置後、`SKILL.md`、運用文書9件、初期化手順、両テンプレートがそろっていることを確認します。

  ```sh
  test -f .agents/skills/aide/SKILL.md
  ```

導入後は[GitHub認証とProjectの初期化](#github認証とprojectの初期化)に従い、`GH_HOST`を自組織ホストに固定して初期化します。
初期化で確定したホストはProject設定の`host`へ記録され、日常作業の設定解決で`origin`・`GH_HOST`・Project URLのホストと照合されます。
不一致や`GH_HOST`の外れがある場合は、GitHubへの読み書きをせず停止します。
Enterprise実環境での検証は利用者側で行う前提とし、検証項目は[初期化手順の前提条件](.agents/skills/aide/references/init.md#前提条件github-enterprise)に列挙しています。

## 代替手段として aide-install を使う

コピー対象は[導入マニフェスト](scripts/aide_install_manifest.json)に限定します。
Project設定は同梱の[中立テンプレート](.agents/skills/aide/project.json.template)から供給し、配布元cloneの `.agents/project.json` と `.agents/project.local.json` はコピー・npm梱包しません。
導入先に共有設定がある場合は競合として保持し、値を差分出力せず停止します。
`AGENTS.md` 本体の代わりに案内テンプレートを配布します。

旧世代の運用文書と案内テンプレートは、新しいスキル内配置へ移行できます。
移行先がない場合は最も新しい旧世代のファイルを選び、編集内容を保持してリンクを新配置へ書き換えます。
複数の旧世代や新配置が共存する場合、移動元以外の旧ファイルは改行コードを正規化した内容が既知の旧配布版と一致するときだけ削除対象になります。
編集済み・照合できない旧ファイルは保持して競合として報告します。
同じパスの旧版スキルも既知の旧配布版と一致する場合だけ更新します。
dry-runでは削除対象と競合を区別して表示します。

Node.js 18以降とPython 3.9以降が必要です。
まずdry-runで追加・同一・移動・競合と、旧配置・新配置が共存する場合の旧配置ファイルの削除対象を確認します。
dry-runはファイルを変更しません。
インストーラーは導入先の `AGENTS.md` を作成・変更しません。

```sh
npx --yes --package=github:nekolife1984/AIDE aide-install /path/to/existing-repository --dry-run
```

計画に問題がなければ、明示的に `--apply` を付けて適用します。

```sh
npx --yes --package=github:nekolife1984/AIDE aide-install /path/to/existing-repository --apply
```

この方法では公開GitHubリポジトリからCLIを取得します。
ネットワーク接続が必要です。
AIDEをclone済みの場合は、同梱のPythonスクリプトを直接実行することもできます。

```sh
python3 /path/to/AIDE/scripts/aide_install.py /path/to/existing-repository --dry-run
python3 /path/to/AIDE/scripts/aide_install.py /path/to/existing-repository --apply
```

通常のコピー対象に競合が1件でもあれば、全件を表示して書き込みを停止します。
競合ファイルを手動で退避または統合してから再実行してください。
旧配置の競合は必要な記載を新配置に統合してから旧ファイルを退避します。
導入・移行後は上記の手順で aide の初期化手順を実行し、旧配置を参照する `AGENTS.md` のリンク更新案を確認してください。
`AGENTS.md`は配布されたテンプレートを使い、初期化手順が変更案を提示して確認・承認を得てから作成または既存内容へ統合します。
インストール時に `AGENTS.md` は作成・変更しません。

既存の `.gitignore` は、Gitで `.agents/project.local.json` が無視されるか確認します（Gitが必要です）。
不足時は末尾への追記案を表示し、`--apply` を対話端末（TTY）で実行して `y` または `yes` と回答した場合だけ追記します。
既存内容と権限は保持します。
拒否・入力終了・非対話実行では、他の導入ファイルも含めて変更せず停止します。
既に無視される場合は確認も重複追記もしません。
下位の `.agents/.gitignore` の否定ルール等により追記後も無視されない場合は、追記と導入ファイルをロールバックして停止するため、ルールを手動で統合してください。
`.env` 等の他の統合案は引き続き手動で確認・反映します。

`.gitignore` がない場合は、dry-runで `[追加] .gitignore` と表示し、`--apply` でマニフェストで指定された配布内容から作成します。
dry-runは確認や書き込みを行わず、同一ファイルはそのまま保持され、再実行できます。

## GitHubテンプレートから新規作成する

GitHubで **Use this template** を選んで自分のリポジトリを作成します。
GitHub.comなら`github.com`、GitHub Enterpriseなら自組織のホストを使い、`<OWNER>`と`<REPOSITORY>`を置き換えてcloneします。
以降の認証ホスト・origin・Project URLも同じホストに揃えてください。

```sh
git clone https://<HOST>/<OWNER>/<REPOSITORY>.git
cd <REPOSITORY>
```

clone後は上記の認証を確認し、AIエージェントに aide の初期化手順の実行を依頼します。

## Project設定をチームで共有する

初期化手順は主作業ツリーで実行し、**共有する／共有しない**を選択します。
未回答・未承認のまま保存先を決めません。

- **共有する**：Git管理対象の`.agents/project.json`へ保存。
  同じRepositoryをcloneしたメンバーは、自分のGitHub認証とProjectアクセス権で共有設定を照合して利用できます。
  未追跡の初期設定ファイルは、先に利用者がGit追跡対象にしてください。
- **共有しない**：`.agents/project.json`は中立値のまま、`.agents/project.local.json`（ignore対象。
  POSIX環境ではmode `0600`、Windowsではmode対象外）へ保存。
  各cloneで初期化します。
  従来のローカル設定もそのまま利用できます。

共有するとPrivate Projectでも名前・URL・識別情報がRepositoryの読者やGit履歴へ公開されるため、保存前に公開範囲への個別承認を求めます。
設定共有はProjectへのアクセス権を付与しません。
非共有へ戻しても過去の履歴は消えません。
共有・ローカルの両設定に実値がある場合は優先順位で選ばず停止します。
切替は主側の初期化手順で変更・削除内容を確認してから行い、stage・commit・pushは別途承認が必要です。

AIDE自身のテンプレート源泉は中立値を維持します。
共有設定を持つ別Repositoryをfork／テンプレートとして再利用した場合は、origin不一致で停止し、承認なしに設定を中立化しません。
詳しくは[Project設定の管理](.agents/skills/aide/docs/03-project.md#project設定の管理)を参照してください。

## 詳細

- [開発ルール目次](.agents/skills/aide/docs/00_index.md)
- [開発フローの実行順序と参照先](.agents/skills/aide/SKILL.md)
- [GitHub Project初期化の手順と安全境界](.agents/skills/aide/references/init.md)
- [既存リポジトリ向け導入スクリプト](scripts/aide_install.py)
- [導入対象マニフェスト](scripts/aide_install_manifest.json)
