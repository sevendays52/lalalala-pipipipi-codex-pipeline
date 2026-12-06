# 制作ガイド

[プロジェクト概要](README.md) · [ドキュメント一覧](../README.md) · [AGENTS.md](../../AGENTS.md)

キャラクター画像を使って「ララララ ピピピピ」のミーム動画を作るローカルパイプラインです。Codex がちびキャラのポーズや小物を描き、Python と FFmpeg が参考動画のタイミングに合わせて、音声付き MP4 とループ GIF に仕上げます。

## はじめ方

Python 3.10 以降、[`uv`](https://docs.astral.sh/uv/)、[FFmpeg](https://ffmpeg.org/) が必要です。イラストの作成には Codex の画像生成ツールを使います。

1. [ビリビリのエイメス動画](https://www.bilibili.com/video/BV1CGn36xEhL/)を見て絵柄、構図、弾む動きを確認します。6・7 の手振りは 3〜5 秒付近です。動画と内容が異なる場面は `plan` のポーズや小物の指示に従います。[参考画像の準備](../../assets/reference/README.md)
2. 収録済みの `assets/audio/reference-audio.wav` は 19.67 秒のタイムラインに合っており、MP4 に自動で使われます。別の音源を使うには、ファイルを添付するか、ローカルのパスを指定します。[音源の準備](../../assets/audio/README.md)
3. Codex にキャラクター画像を 1 枚添付し、[はじめ方のプロンプト](README.md#はじめ方)を貼り付けます。`plan` の `reference_url` で参考動画を確認できます。

## 絵柄を確認する試し描き

全編を作るときは、収録済み MOV のメガホンの最初のフレームを使います。次のコマンドを実行し、画像生成ツールに `assets/reference/frames/frame-000.png` だけを画像として渡します。`[外見の特徴]` には添付画像で確認した髪型と髪色、目の色、服、小物を書きます。

```sh
uv run pipeline.py references --motion megaphone
```

```text
添付した元動画のフレームを絵柄と構図の基準にして、メガホンの場面を一枚描いてください。
キャラクターの外見は [外見の特徴] です。元動画と同じ程度まで簡略化してください。
低い位置で斜めに並ぶ目、丸みのある上まぶた、小さな光の点と単純な虹彩の色面、小さく平たい口を合わせてください。髪は大きなかたまりと少数の短いハイライトで表し、輪郭には柔らかい色付きの線を使います。頭を画面いっぱいに描き、上半身は下端で短く切ります。メガホンは左手前に置き、丸い手を腕や袖から独立させます。純黒（#000000）の背景に正方形で一枚描きます。
```

元のフレームと試し描きを同じ大きさで見比べます。

- **構図**では、頭の大きさ、左右の目の高さの差、上半身の切れ方、手前のメガホンの大きさを確認します。
- **顔**では、まぶたと口の形を確認します。白目が広すぎたり光の反射が何層もあったりする場合は、その部分を簡略化します。
- **線と陰影**では、柔らかい輪郭と大きな色面を確認します。細かな毛束、縫い目、強い光沢が増えた箇所だけを描き直します。指定した色や小物も確認します。

確認した一枚を `workspace/jobs/<job>/style-pilot.png` に保存します。次の場面を生成するときは、**画像 1 を絵柄と構図の参考にする元フレーム、画像 2 を外見と色の参考にする試し描き**と明記し、同じ外見の説明を使います。対応する場面がない場合は近い元フレームを絵柄の参考にし、ポーズと小物は `plan` の指示に従います。一つのマスを直すときはそのマスと元フレームを添え、変更箇所と残す箇所を指定します。

## シーンごとの作業

| 動作 | ポーズ数 | 小物 |
| --- | ---: | --- |
| `megaphone` メガホン | 3 | シートに描き込みます。 |
| `bell` ベル（オプション） | 3 | シートに描き込みます。 |
| `button` ボタン | 2 | `press_highlight` は任意です。 |
| `lightsticks` ペンライト | 3 | シートに描き込みます。 |
| `head_pat` 頭をなでる | 2 | `pat_hand`、`heart` |
| `glasses_wave` メガネと手振り | 1 | `wave_glove` |
| `67` 数字を持ち上げる（標準） | 1 | `six_hand`、`seven_hand` |

```sh
uv run pipeline.py register-design --job my-character --image /path/to/character.png
uv run pipeline.py plan --job my-character --motion button --lang ja
uv run pipeline.py import-sheet --job my-character --motion button --image /path/to/button-sheet.png
uv run pipeline.py render --job my-character --motion button --format gif
```

`plan` のシート順は左上、右上、左下、右下です。使わないマスは黒で埋めます。透過素材は `import-overlay --job <job> --motion <id> --overlay <id> --image <path>` で取り込みます。作画や再生成の基準は[品質チェック](#品質チェック)を参照してください。

### 6・7 の手振り

`plan --motion 67` に表示されるビリビリ動画と素材の指示を参照します。正面のポーズは左上に 1 枚だけ描きます。黄色い 6 と手、ピンクの 7 と手は、それぞれ透過レイヤーに分けます。数字と手が交互に上がり、頭は軽く傾きながら上下に弾みます。

```sh
uv run pipeline.py render --job my-character --motion 67
uv run pipeline.py render --job my-character
uv run pipeline.py plan --job my-character --variant bell
uv run pipeline.py render --job my-character --variant bell
```

1 つ目は 6・7 のシーンだけを、2 つ目は 6・7 を含む標準の全編を出力します。ベルを入れる場合は、準備と書き出しの両方で `--variant bell` を指定します。`--audio` を省略すると既定の WAV を使います。無音の MP4 には `--silent`、GIF だけの場合は `--format gif` を使います。

## フォルダー構成

| パス | 内容 |
| --- | --- |
| [`AGENTS.md`](../../AGENTS.md)、[`docs/`](../README.md) | Codex の作業手順、作画・動き・確認の指示 |
| [`presets/`](../../presets/) | ポーズ ID、参考フレーム、タイムライン、動きのトラック |
| [`assets/reference/`](../../assets/reference/README.md) | 元動画 `source/`、抽出画像 `frames/`、参考シート `sheets/`、試作用 `examples/` |
| [`assets/audio/`](../../assets/audio/README.md) | 元動画に時間を合わせた WAV や作業用音源 |
| `workspace/jobs/<job>/` | キャラクター画像、生成シート、透過レイヤー |
| `output/<job>/` | MP4 とループ GIF |

## 品質チェック

1. `plan` の `reference_url` でビリビリ動画を開き、必要に応じて参考シートを見ます。髪や服、小物は添付画像と、構図、顔の大きさ、腕のない手はビリビリ動画と比べます。各場面の小物はプリセットに合わせ、シートの順序、空きマスの黒、透過素材の縁も確認します。
2. 動作ごとに 30 fps で試写します。胴体を安定させながら、上昇、頂点、下降、着地時のつぶれと戻りを確認します。ボタンの台座などは位置を固定します。6・7 では頭が上下に弾みつつ左右に傾き、画面上端に触れないこと、手と数字が交互に上がり顔を覆いすぎないことを確認します。
3. 作画の修正点は動作とポーズ ID、またはレイヤー ID で記録します。該当箇所だけを再生成し、確認済みの絵を再利用します。再生中だけ違和感が出る場合は、切り替え、位置、回転の中心、タイミングを先に調整します。
4. キャラクターを一つのポーズで固定し、別レイヤーの `wave_glove` を手のひらの付け根で回転させます。左右に振り切ったフレームを比べ、手が動く範囲の外で目、表情、メガネ、頭、胴体が動いていないことを確認します。
5. 直前の版と前後のシーンを見比べます。全編を書き出す前に、シーンのつながり、MP4 の音声タイミング、GIF のループを確認します。

## 動きの調整

[プリセット](../../presets/lalalala-pipipipi.json)の `scenes` は 0 起点のフレーム範囲です。`start` を含み、`end` は含みません。`cues` にはシーン内の相対フレームとポーズ ID を指定します。輪郭や接触が変わるときはポーズを追加し、連続した弾みや傾きはモーショントラックで調整します。

```sh
uv run pipeline.py render --job my-character --motion megaphone --motion-track presets/lalalala-bounce.json
```

[6・7 のトラック](../../presets/lalalala-67-bounce.json)はフレーム 77 から自動で適用されます。最後の場面には[手振り用トラック](../../presets/lalalala-wave.json)が適用されます。手振りを調整するときは、体の行を `[0, 0, 1, 1, 0]` のままにし、`layer_motion.wave_glove` だけを変更します。

各行には x/y の移動量と倍率、回転角度を指定します。`pinned` で絵の一部を固定し、`layer_motion` でレイヤーを個別に動かせます。`--gif-width 320` で GIF だけを横幅 320px にします。

## 出典と権利

- **README の出力結果**は、韓国のバーチャル配信者 **독케익（dogcake）** のキャラクターデザインを参考にしています。[독케익 の CHZZK チャンネル](https://chzzk.naver.com/b68af124ae2f1743a1dcbf5e2ab41e0b)
- エイメス（Aemeath）は Kuro Games の『鳴潮』に登場するキャラクターです。 [公式キャラクター動画](https://www.youtube.com/watch?v=H8gGJgMvr9w)
- 原曲はヨルシカの「又三郎」です。 [公式ディスコグラフィー](https://yorushika.com/discography/detail/20/)
- 絵柄と動きは `心月狐の御者` が 2026 年 10 月 18 日に投稿したエイメス動画を参考にします。6・7 の手振りは 3〜5 秒付近です。タイムラインと補助の参考シートには、制作時に使った別の 19.67 秒の編集版を利用しています。[ビリビリのエイメス動画](https://www.bilibili.com/video/BV1CGn36xEhL/)
- MP4 には指定した音源を優先し、指定がなければ作業フォルダーの既定の WAV を使います。既定の WAV はタイムラインの基準にした MOV から抽出しています。[音源の準備](../../assets/audio/README.md)

キャラクター、映像、音楽、録音の権利はそれぞれの権利者に帰属します。基準の MOV と既定の WAV はリポジトリに収録しています。抽出フレーム、作業用画像、出力ファイルはローカルフォルダーに保存します。公開再配布には、それぞれの素材に適用される利用許諾が関係します。 [Kuro Games の二次創作ガイドライン](https://wutheringwaves.kurogames.com/p/en/produce.html)
