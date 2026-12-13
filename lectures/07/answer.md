# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 の `cloudfront_distribution_id`：`EU4D35VARBLMK`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`（本文は `{"message":"Unauthorized"}`）
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-07T05:59:33.963000+00:00 2026/12/07/[$LATEST]c99c97aa4b9b45ee9f4ff26378535042 Using model: us.amazon.nova-lite-v1:0
2026-12-07T05:59:34.885000+00:00 2026/12/07/[$LATEST]c99c97aa4b9b45ee9f4ff26378535042 Bedrock response: {"output": {"message": {"content": [{"text": "Terraform は、インフラストラクチャをコードとして管理するためのオープンソースツールです。あらかじめ定義された設定ファイルを使用して、複数のクラウドサービスやオンプレミス環境におけるインフラの自動化と一貫性を高めることができます。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 11, "outputTokens": 56, "totalTokens": 67, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-07T05:59:34.904000+00:00 2026/12/07/[$LATEST]c99c97aa4b9b45ee9f4ff26378535042 REPORT RequestId: c403f012-160e-4a03-bee7-f46f00421c91	Duration: 2764.49 ms	Billed Duration: 3127 ms	Memory Size: 128 MB	Max Memory Used: 90 MB	Init Duration: 362.40 ms
```

- 気づき・疑問：
  - STEP 1 で自分のアカウントの Bedrock を呼べた。ログにも `Switching to the shared Bedrock role` の行はなく（`?Switching ?Error` で絞っても 0 行）、自分のアカウントの Nova Lite で答えていた。
  - plan を `sed` で伏せると、共有の Bedrock のロール（運営のアカウント）の ID も `<ACCOUNT_ID>` になる。伏せた plan だけを見ると自分のアカウントのロールに見えるので、読むときに注意が要ると思った。
  - apply は 202 秒で、そのうち CloudFront の作成が 3 分 9 秒だった。
  - ログイン前の `curl` の 401 には `x-amzn-errortype: UnauthorizedException` が付いていた。このときは Lambda のログに 1 行も出ず、画面から質問したときに初めて記録が出た。problem.md のとおり、API Gateway の段階で止まっていた。
  - `REPORT` の `Billed Duration`（3127 ms）は、`Duration`（2764.49 ms）と `Init Duration`（362.40 ms）を足した値とほぼ同じだった。初回の起動の時間も、課金される時間に入っているように見える（料金の規則そのものは確かめていない）。

演習は Codespaces ではなく、手元の Mac（Terraform 1.17.3、AWS CLI 2.43.3、Node.js 26.5.0）で行った。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：発展2 の 2-1 まで（基礎・実装・発展1・発展2-1）
- やったこと：
  - 基礎：動作と公開範囲を実物で確かめ、構成を役割ごとに分け、月額を試算した。
  - 実装：`model_id` を Nova Micro に変えて比べ、元に戻した。
  - 発展1：接続先を Gemini API に変えた。キーは Secrets Manager に置いた。上限で切れた回答が 200 で返る問題を見つけて直し、最後に Bedrock に戻した。
  - 発展2-1：エイリアス経由の構成にし、先に決めた基準でカナリア・切り替え・切り戻しを行った。CLI で変えたときのずれも確かめた。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：

  **動作**（STEP 5 のログ。時刻は UTC）
  - 2026-12-07 05:59:34 に、画面から「Terraform とは何ですか？2文で教えてください」を送り、2 文の回答が返った。
  - モデルは `us.amazon.nova-lite-v1:0`。トークン数は入力 11、出力 56 で、`stopReason` は `end_turn`。
  - `Duration` は 2764.49 ms。これは関数ができて最初の呼び出しで、別に `Init Duration` が 362.40 ms 付いていた。メモリは 128 MB のうち 90 MB を使った。
  - 同じ質問を、`aws lambda invoke` で Lambda に直接 3 回送った（06:03〜06:04）。出力は 40〜69 トークンだった。起動済みのときの 2 回の `Duration` は 452・722 ms だった。

  **公開範囲**
  | 対象 | 誰が使えるか | 確かめたこと |
  |---|---|---|
  | 画面の URL（CloudFront） | URL を知っていれば誰でも開ける。ただしログイン画面までで、質問はできない | ログインせずに `index.html` と `config.js` を取得すると 200。`config.js` には API の URL・リージョン・ユーザープール ID・クライアント ID が入っている（どれも秘密の値ではない） |
  | 画面ファイルの S3 バケット | CloudFront からだけ読める | バケットに直接 `curl` すると 403 |
  | API（`POST /chat`） | Cognito でログインした人だけ | トークンなしの `curl` は 401。Lambda のログにも出なかった（演習の気づき）。CORS の `OPTIONS` だけは認証なし |
  | サインアップ・ログイン | 画面からのサインアップはできない。ログインできるのは `allowed_emails` の 1 アドレスだけ | 作ったユーザープールで `AllowAdminCreateUserOnly` が `True`、ユーザーは 1 人 |

  **構成**（`terraform state list` は 44 行。リソースが 36、データソースが 8）
  | 役割 | 対応するリソース |
  |---|---|
  | 画面の配信（CDN） | `aws_cloudfront_distribution.website`、`aws_cloudfront_origin_access_control.website` |
  | 画面ファイルの保存 | `aws_s3_bucket.website` と、その公開ブロック・バケットポリシー・CORS の 3 つ。`aws_s3_object` が 4 つ（JS・CSS・`index.html`・`config.js`） |
  | 利用者の認証 | `aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]` |
  | API の入口 | `aws_api_gateway_rest_api.chatbot` と、`/chat`・`POST`・Cognito のオーソライザー・Lambda との統合・`OPTIONS` の 8 つ・エラー時の CORS の 2 つ・デプロイ・ステージ `prod`（計 17） |
  | アプリの処理 | `aws_lambda_function.chat`、`aws_lambda_permission.api_gateway`（API Gateway からの呼び出しの許可）、`aws_iam_role.chat_lambda`、`aws_iam_role_policy_attachment.chat_lambda_basic` |
  | 回答の生成 | Bedrock そのものは Terraform のリソースではない。呼び出す権限の `aws_iam_role_policy.chat_lambda_bedrock` と、Lambda の環境変数 `MODEL_ID` が対応する |
  | ログ | `aws_cloudwatch_log_group.chat_lambda`（保持 7 日） |
  | state の保存先 | Terraform の外で、`setup-state-bucket.sh` が作った S3 バケット |

  **月額試算**
  - 前提：利用者 100 人 × 1 日 10 回 × 20 日 = 1 か月 20,000 回。リージョンは us-east-1。
  - トークン数は 2 通りで計算した。推論以外は A・B で同じと仮定した。
    - A：ログで測った 1 往復の値（入力 11、出力 55。出力は Nova Lite の 4 回の平均 54.75 を丸めた）
    - B：会話を続けた場合を大きめに見た値（入力 1,000、出力 512。512 は `index.py` の `maxTokens` の上限）
  - 単価は、AWS の価格表 API（`aws pricing get-products`、2026-12-07 に取得）の us-east-1 のオンデマンドの値。`us.` で始まる推論プロファイルは、呼び出したリージョンの通常の料金になる（Bedrock のドキュメントの記述）。

  | 項目 | 単価 | 量（1 か月） | 月額（無料利用枠を引く前） |
  |---|---|---|---|
  | Bedrock Nova Lite（A） | 入力 0.06 ドル、出力 0.24 ドル（100 万トークンあたり） | 入力 22 万・出力 110 万トークン | 0.28 ドル |
  | Bedrock Nova Lite（B） | 同上 | 入力 2,000 万・出力 1,024 万トークン | 3.66 ドル |
  | Lambda のリクエスト | 100 万回あたり 0.20 ドル | 20,000 回 | 0.004 ドル |
  | Lambda の実行時間 | 1 GB 秒あたり 0.0000166667 ドル | 1 回 1 秒 × 0.125 GB と仮定して 2,500 GB 秒 | 0.04 ドル |
  | API Gateway（REST） | 100 万回あたり 3.50 ドル | 20,000 回 | 0.07 ドル |
  | CloudFront | 日本向けの転送 1 GB あたり 0.114 ドル、HTTPS 1 万回あたり 0.012 ドル | 1 人 1 日 1 回画面を開くとして 2,000 回。1 回 4 ファイル、約 0.25 MB（圧縮後） | 0.07 ドル |
  | CloudWatch Logs | 取り込み 1 GB あたり 0.50 ドル | 1 回約 1.5 KB（測った値）で 29 MB | 0.01 ドル |
  | S3（画面ファイル） | 1 GB 月あたり 0.023 ドル | 約 1.1 MB | 0.01 ドル未満 |
  | Cognito（Essentials） | 月間アクティブユーザー 1 人あたり 0.015 ドル | 100 人 | 1.50 ドル |
  | 合計 | | | A：約 1.97 ドル、B：約 5.35 ドル |

  - 推論の月額は、A で 0.28 ドル、B で 3.66 ドル。会話の長さで 10 倍以上変わる。どちらも出力の料金が大きい（出力の単価は入力の 4 倍）。
  - 無料利用枠を引く前でいちばん高いのは、A では Cognito（1.50 ドル）、B では推論（3.66 ドル）。ユーザープールが Essentials になっていたことは、`describe-user-pool` で確かめた。
  - 無料利用枠の条件（AWS の料金ページで確かめた。配布されたアカウントに当てはまるかは確かめていない）：
    - Lambda：毎月 100 万リクエストと 40 万 GB 秒
    - API Gateway：REST API の呼び出し 100 万回。新しい顧客が登録から 12 か月だけ
    - CloudFront：毎月 1 TB と 1,000 万リクエスト（Always Free）
    - CloudWatch Logs：毎月 5 GB
    - Cognito：Lite・Essentials で月間アクティブユーザー 1 万人まで。12 か月で切れない
    - Bedrock のオンデマンド推論：無料利用枠の記載はない
  - この条件が当てはまれば、残るのは主に Bedrock の推論になる。S3 の条件は確かめていない。なお、2025 年 7 月 15 日以降に作ったアカウントには、最大 200 ドルのクレジットもある。
  - 試算に入れていないもの：
    - state 用のバケット
    - ブラウザが送る CORS の `OPTIONS`。数えると API Gateway は最大で 2 倍の 0.14 ドル。課金されるかは確かめていない
    - 発展1 の Secrets Manager（1 件あたり月 0.40 ドル）
- AI ツールを使った箇所と、自分で確かめた範囲：
  - Claude Code：AWS CLI と Terraform の準備、plan・apply、ログの集計、料金の調査と試算、コードの変更、answer.md の下書き。Codex：answer.md のレビュー。
  - 自分で：取り組む範囲の決定、AWS ログインの許可、画面へのログインと動作の確認、API キーの保存。plan・ログ・数値は自分で読んで確かめた。
- 気づき・疑問：
  - エラー 0 件でも、回答が正しいとは限らない。上限で切れた回答も、キリル文字が混じった回答も 200 で返り、`stopReason`・`finishReason` と回答の中身を見て初めて気づいた。
  - 2-1 のカナリアは `Hello` だけだったので、実装で見た日本語の崩れは基準で止められなかった。実際に近い日本語の質問も送るべきだった。
  - 10% を 30 回では、Green はコールドスタートを除いて 3 回しかなく、応答時間の差がばらつきの範囲かは判断できない。
  - 推論の料金は会話の長さで 10 倍以上変わり、短い会話なら Cognito のほうが高かった。
  - 古いバージョンを残しておけば、20 秒ほどで戻せた。ただ、提供元がモデル自体を変えた場合は、戻しても元に戻らないと思う（確かめていない）。

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`terraform.tfvars` の `model_id` を、`us.amazon.nova-lite-v1:0` から `us.amazon.nova-micro-v1:0` に変えた。価格表 API で見ると、Nova Micro の単価は Nova Lite より安い（入力 0.035 ドル、出力 0.14 ドル。どちらも 100 万トークンあたり）。安いモデルに替えたとき、回答がどう変わるかを確かめるため。
- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.` 変わるのは `aws_lambda_function.chat`（update in-place）の環境変数 `MODEL_ID` だけで、出力の `model_id` も変わる。

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
        tags                           = {}
        # (32 unchanged attributes hidden)

      ~ environment {
          ~ variables = {
              ~ "MODEL_ID"                = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"
                # (1 unchanged element hidden)
            }
        }

        # (3 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

- 変更の前後の結果（同じ質問での違い）：
  - 質問は演習と同じ「Terraform とは何ですか？2文で教えてください」。`aws lambda invoke` で、変更の前後に 2 回ずつ送った。

  | | ログの `Using model:` | 入力・出力トークン | `Duration` | 回答 |
  |---|---|---|---|---|
  | 変更前（Lite） | `us.amazon.nova-lite-v1:0` | 11・69、11・40 | 722・452 ms | 2 回とも自然な 2 文 |
  | 変更後（Micro） | `us.amazon.nova-micro-v1:0` | 11・64、11・80 | 2550 ms（`Init Duration` 352 ms 付き）・607 ms | 1 回目に「インフラストラク**тур**・アズ・コード」と、キリル文字が混じった。2 回目は「デクラレーティブなハードウェアおよびソフトウェアのインフラを定義します」という不自然な文だった |

  - apply のあとの最初の呼び出しには `Init Duration` が付いていた。環境変数を変えると、新しい実行環境で起動し直すように見える。
  - トークン数と応答時間は 2 回ずつしか測っていないので、差があるとは言えない。回答の質は、この 2 回では Micro のほうが悪く見えた。安いモデルに替えるなら、日本語の回答を何回か見て確かめる必要があると思った。
- 戻し方と、戻した結果：`terraform.tfvars` の `model_id` を手で `us.amazon.nova-lite-v1:0` に書き戻した（`terraform.tfvars` は Git に入っていない）。書き戻したあとのファイルは、変更前に取っておいた写しと同じだった。
  - plan は `Plan: 0 to add, 1 to change, 0 to destroy.`（`MODEL_ID` が `"us.amazon.nova-micro-v1:0" -> "us.amazon.nova-lite-v1:0"`）。
  - apply は `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`
  - 戻したあとに同じ質問を送ると、ログの `Using model:` は `us.amazon.nova-lite-v1:0` に戻っていた。もう一度 `terraform plan` を実行すると `No changes.`（`-detailed-exitcode` で 0）だった。

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：Gemini API の `generateContent`（`https://generativelanguage.googleapis.com/v1beta/models/<モデル>:generateContent`）。モデルは `gemini-3.5-flash-lite` で、今までと同じ環境変数 `MODEL_ID` で渡した（`terraform.tfvars` の `model_id`）。変更の差分は `results/dev1_gemini.diff` に保存した。
- API の仕様（認証・リクエストとレスポンスの形）：
  - 認証：ヘッダー `x-goog-api-key` に API キーを入れる。
  - リクエスト：`contents` に発言を並べる。1 つの発言は `{"role": "user" か "model", "parts": [{"text": ...}]}`。生成の設定は `generationConfig`（`maxOutputTokens: 512`、`temperature: 0.7`、`topP: 0.9`。Bedrock のときと同じ値にした）。
  - レスポンス：回答は `candidates[0].content.parts[].text`、止まった理由は `candidates[0].finishReason`、トークン数は `usageMetadata`（`promptTokenCount`・`candidatesTokenCount`）。
  - `parts` には `text` のほかに `thoughtSignature`（長い不透明な文字列）が付いていた。ログが長くなるので、ログには書かないようにした。
  - HTTP の呼び出しは、標準ライブラリの `urllib.request` で書いた。タイムアウトは API Gateway の上限（29 秒）より短い 25 秒にした。
  - 画面とやりとりする履歴の役割は `assistant` のままにし、Gemini に送るときだけ `model` に変えた。
- API キーの渡し方：
  - キーは、Terraform を通さずに Secrets Manager に保存した（`simplechat/gemini-api-key`）。保存のコマンドは自分でターミナルで実行し、`.env` から環境変数で渡したので、キーは画面にも、コードやログにも出ていない。
  - `lambda.tf` に、次の 3 つを足した。
    - `data "aws_secretsmanager_secret"`：名前からシークレットを探す
    - `aws_iam_role_policy.chat_lambda_gemini_secret`：このシークレットの ARN だけを対象にした `secretsmanager:GetSecretValue` の権限
    - 環境変数 `GEMINI_SECRET_ARN`
  - `index.py` では、`get_secret_value` で 1 回だけキーを読み、グローバル変数に入れておく。
  - plan は `Plan: 1 to add, 1 to change, 0 to destroy.` だった。権限の追加と、`aws_lambda_function.chat` の `source_code_hash`・環境変数（`GEMINI_SECRET_ARN` の追加、`MODEL_ID` の変更）の更新である。
  - state にキーが入っていないことも確かめた。state 用のバケットにはバージョニングで過去の state が残っているので、12 版すべてを読んだ。キーの形の文字列（`AIza…`）はどれにもなかった。データソースの属性も `arn`・`name`・`kms_key_id`・`policy` などだけで、値を入れる欄はなかった。Lambda のロググループ（87 件）にもなかった。
- 観測した失敗と、その原因・修正の根拠：

  | どこで | 送ったもの | 結果 | 原因と修正 |
  |---|---|---|---|
  | `curl` | Bedrock（Nova）の形のまま（`messages`・`inferenceConfig`） | 400 `INVALID_ARGUMENT`。`Unknown name "messages": Cannot find field.` | 項目の名前が違う。`contents`・`parts`・`generationConfig` に変えた |
  | `curl` | API キーなし | 403 `PERMISSION_DENIED` | 認証がない。`x-goog-api-key` ヘッダーで送る |
  | `curl` | 履歴の役割を `bot` にした | 400。`Role 'bot' is not supported. Please use a valid role: user, model.` | 役割は `user` と `model` だけ。`assistant` を `model` に変えて送るようにした |
  | `curl` | 履歴の役割を `assistant` のままにした | **200 で通った**。入力トークン数は `model` にしたときと同じ 11 | 仕様に書かれた値ではないのに受け付けられた。今後も通るとは限らないので、エラー文と仕様のとおり `model` に変える方針は変えなかった |
  | Lambda | 「Terraform とは？」（長さを指定しない質問） | 200 で返ったが、`finishReason` が `MAX_TOKENS`（出力 508 トークン）で、回答が「手順書を作るのが大変で、」と文の途中で切れていた | `maxOutputTokens: 512` で止まったのに、画面には何も伝わらない。`finishReason` が `MAX_TOKENS` のときは、回答の最後に「（回答が長いため、途中で切れています）」を付けるようにした。再デプロイ（`0 to add, 1 to change, 0 to destroy`）のあと、同じ質問の `aws lambda invoke` の結果（200）に付くことを確かめた |

  - 429（利用の上限）は起きなかった。わざと上限まで呼ぶことはしていない。
  - 料金と上限（2026-12-13 に公式ページで確認）：無料枠では無料。有料枠は 100 万トークンあたり入力 0.30 ドル、出力 2.50 ドル。上限はプロジェクトごとで、AI Studio で確かめる。講座の資料の目安は毎分 15 回・1 日 500 回程度。
  - `MAX_TOKENS` のとき、出力トークン数は上限の 512 ではなく 508 だった。理由は分からない。
- 動作の結果（Lambda のログなど）：演習と同じ質問を、`aws lambda invoke` で 2 回送った。2 回とも `finishReason` は `STOP`。
  - 1 回目：入力 12・出力 61 トークン。`Duration` は 3095.57 ms で、`Init Duration` 330.04 ms が付いていた。シークレットの読み出しもこの回に入る。
  - 2 回目：入力 12・出力 50 トークン、705.71 ms。
  - 履歴つきの質問（「今の説明を、小学生にも分かるように1文で言い換えてください」）も、前の発言をふまえた 1 文で返った。返ってきた履歴の役割は `user, assistant, user, assistant` のままだった。

```text
2026-12-07T06:23:22.094000+00:00 2026/12/07/[$LATEST]17a0ebdd7af8406eb0e9fe9e62456647 Using model: gemini-3.5-flash-lite
2026-12-07T06:23:23.471000+00:00 2026/12/07/[$LATEST]17a0ebdd7af8406eb0e9fe9e62456647 Gemini response: {"text": ["Terraformとは、クラウドインフラストラクチャの構築・変更・バージョニングをコードによって自動化するツール（IaCツール）です。\nAWSやAzureなど複数のクラウドサービスに対応しており、人間が読みやすいコードでインフラの構成を安全かつ一元管理できます。"], "finishReason": "STOP", "usageMetadata": {"promptTokenCount": 12, "candidatesTokenCount": 61, "totalTokenCount": 73, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 12}], "serviceTier": "standard"}, "modelVersion": "gemini-3.5-flash-lite"}
2026-12-07T06:23:23.474000+00:00 2026/12/07/[$LATEST]17a0ebdd7af8406eb0e9fe9e62456647 REPORT RequestId: a6a23c30-55cf-459c-84dc-64a4e22d7845	Duration: 3095.57 ms	Billed Duration: 3426 ms	Memory Size: 128 MB	Max Memory Used: 92 MB	Init Duration: 330.04 ms
```

- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：
  - `git restore simplechat/lambda/index.py simplechat/terraform/lambda.tf` でコードを戻し、`terraform.tfvars` の `model_id` を手で `us.amazon.nova-lite-v1:0` に戻した。
  - plan は `Plan: 0 to add, 1 to change, 1 to destroy.` だった。Secrets Manager の権限が削除され、`aws_lambda_function.chat` の `source_code_hash` が元の値に、環境変数は `GEMINI_SECRET_ARN` が消えて `MODEL_ID` が戻る。apply は `Apply complete! Resources: 0 added, 1 changed, 1 destroyed.`
  - そのあとの質問で、ログの `Using model:` は `us.amazon.nova-lite-v1:0` だった。`terraform plan` は `No changes.`、`git status` で `simplechat/` に変更はない。
  - シークレットは残してあり、片付けのときに削除する。

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：エイリアス `live` を 30 回呼び（problem.md の手順 4 のコマンド。質問は `Hello`）、Green（最新のバージョン）が次の 3 つをすべて満たせば切り替える。1 つでも満たさなければ切り戻す。
  1. エラーが 0 件。応答の `statusCode` がすべて 200 で、ログに `Error:` の行がない。
  2. 応答時間：コールドスタートの行（`Init Duration` が付いた行）を除いた `Duration` の中央値が、Blue の中央値の 2 倍以下。
  3. 回答：`Hello` への返事として自然な内容で、`stopReason` が `end_turn` である（`max_tokens` で切れていない）。
  - 件数が少ないとき：コールドスタートを除いた Green の呼び出しが 3 件未満なら、30 回を追加で呼ぶ。追加は 2 回まで。
- 2-1 Green の変更：`terraform.tfvars` の `model_id` を `us.amazon.nova-micro-v1:0` に変えた（1 か所）。Blue はバージョン 1（Nova Lite）、Green はバージョン 2（Nova Micro）。実装で直接切り替えたのと同じ変更を、今度は一部だけに流して確かめた。
  - 準備として、problem.md の 4 か所を変えた。`lambda.tf` に `publish = true`、`lambda_alias.tf` を新しく作成、`variables.tf`・`outputs.tf` に変数と出力を追加、`api_gateway.tf` の呼び出し先と許可をエイリアスに変えた。
  - エイリアス化の apply のあと、最初のバージョンは `1` だった。
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：

  | 段階 | plan の最後の行 | 変わるもの |
  |---|---|---|
  | エイリアス化 | `Plan: 3 to add, 3 to change, 2 to destroy.` | 作成は `aws_lambda_alias.live`。更新は統合の `uri`、ステージの `deployment_id`、Lambda の `publish`（`false -> true`）。置き換えは、デプロイ（`triggers` が変わる）と、呼び出しの許可（`qualifier = "live"` が足される） |
  | カナリア | `Plan: 0 to add, 2 to change, 0 to destroy.` | Lambda の `MODEL_ID` と新しいバージョン、エイリアスの `routing_config` の追加 |
  | 切り替え | `Plan: 0 to add, 1 to change, 0 to destroy.` | エイリアスの `function_version = "1" -> "2"`。`routing_config` の `"2" = 0.1` が消える |
  | 切り戻し | `Plan: 0 to add, 1 to change, 0 to destroy.` | エイリアスの `function_version = "2" -> "1"` |
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：30 回のうち、バージョン 1 が 26 回、バージョン 2 が 4 回答えた。

  | | 回数 | コールドスタート | 応答時間の中央値（コールドスタートを除く） | エラー | `stopReason` | 出力トークン |
  |---|---|---|---|---|---|---|
  | Blue（1、Nova Lite） | 26 | 0 | 526.11 ms（389.61〜929.35） | 0 | すべて `end_turn` | 38〜74 |
  | Green（2、Nova Micro） | 4 | 1（3161.24 ms、`Init Duration` 305.66 ms） | 415.06 ms（403.39〜448.71） | 0 | すべて `end_turn` | 31〜52 |

  - ログのストリーム名の `[1]`・`[2]` と、`Using model:` の行で、バージョンごとに使ったモデルが違うことが分かった。

```text
2026-12-07T06:31:24.274000+00:00 2026/12/07/[2]b716b832e09c4a70a9b323fa9aafcb64 Using model: us.amazon.nova-micro-v1:0
2026-12-07T06:31:24.970000+00:00 2026/12/07/[2]b716b832e09c4a70a9b323fa9aafcb64 REPORT RequestId: 11b72565-7112-44f1-856f-a47551c9629a	Duration: 3161.24 ms	Billed Duration: 3467 ms	Memory Size: 128 MB	Max Memory Used: 90 MB	Init Duration: 305.66 ms
2026-12-07T06:31:25.835000+00:00 2026/12/07/[1]2ae261c3dd9245f181a29d510d1b059e Using model: us.amazon.nova-lite-v1:0
2026-12-07T06:31:26.361000+00:00 2026/12/07/[1]2ae261c3dd9245f181a29d510d1b059e REPORT RequestId: 835588d0-2d0f-4fa2-8a01-dedbaf979530	Duration: 526.13 ms	Billed Duration: 527 ms	Memory Size: 128 MB	Max Memory Used: 90 MB
```

  - Green の 4 回の回答は、どれも `Hello! How can I assist you today? ...` で始まる自然な返事だった。
- 2-1 切り替えたか、切り戻したか、その理由：**切り替えた。** 基準の 3 つをすべて満たしたため。
  - エラーは 0 件。ログに `Error:` はなく、30 回すべて `end_turn` だった。本文の `statusCode` は保存していない。
  - Green の応答時間の中央値は、Blue の 0.79 倍（2 倍以下）。
  - 回答は自然で、`end_turn`。
  - コールドスタートを除いた Green は 3 件で、追加で呼ぶ条件（3 件未満）には当たらなかった。
  - 切り替えのあと、30 回すべてがバージョン 2 だった。
  - そのあと、手順 6 のとおり切り戻しの練習をした。切り戻したあとの 10 回は、すべてバージョン 1 だった。
- 2-1 切り戻しにかかった時間：`terraform.tfvars` を書き換えてから、最初の呼び出しがバージョン 1 で返るまで 23.9 秒だった。
  - plan：11.1 秒
  - apply：7.4 秒。エイリアスの変更そのものは `Modifications complete after 1s`
  - 残りは、plan の表示と、確認の呼び出し
  - plan を読む時間は入っていないので、人が読んで判断すれば、もっとかかる。古いバージョン 1 は残っているので、作り直しは要らなかった。
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
  - `aws lambda update-alias --function-name simplechat-chat --name live --function-version 2` は 0.9 秒で終わり、次の呼び出しはすぐにバージョン 2 になった。
  - そのあとの `terraform plan` は、次のとおり。

```text
  # aws_lambda_alias.live will be updated in-place
  ~ resource "aws_lambda_alias" "live" {
      ~ function_version = "2" -> "1"
        id               = "arn:aws:lambda:us-east-1:<ACCOUNT_ID>:function:simplechat-chat:live"
        name             = "live"
        # (5 unchanged attributes hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

  - **コード（`stable_version = "1"`）のほうにそろえた。** バージョン 1 に戻すのは、手順 6 で plan を読んで決めたことで、コードにも書いてある。CLI での変更は、誰も plan を見ていない変更である。apply して実物を 1 に戻したあと、`terraform plan` は `No changes.` になり、呼び出しもすべてバージョン 1 だった。
  - 逆に、本当の緊急時に CLI で切り戻した場合は、すぐに `terraform.tfvars` の `stable_version` も同じ値に書き換えて、コードを実物に合わせる必要があると思った。そうしないと、次に誰かが apply したときに、切り戻しが元に戻ってしまう。CLI は速い（0.9 秒）が、Terraform の切り戻し（plan と apply で 18.5 秒）との差は 20 秒ほどだった。今回の規模なら、Terraform で戻しても困らないと思った。
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済（2026-12-13）
- `terraform destroy` の最後の行：`Apply complete! Resources: 0 added, 0 changed, 37 destroyed.`
  - `terraform plan -destroy -out=destroy.tfplan` で削除対象を確かめてから、その plan を apply した。37 は、演習の 36 に発展2 のエイリアスを足した数。
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`
  - 手元の Mac では、スクリプトの `delete-objects` の行が `--query` の解析エラーで止まった（何も消えていなかった）。同じ手順を手で実行し、state の版 60 件と削除マーカー 40 件を消して、バケットを削除した。上の行は、そのときの表示。
- 発展1 のシークレット：`aws secretsmanager delete-secret` で、7 日後（2026-12-20）に消える設定で削除した。
- 確認：us-east-1 に、名前が `simplechat` で始まる Lambda・API Gateway・Cognito・S3・IAM ロールと、CloudFront・ログが残っていないことを AWS CLI で確かめた。
