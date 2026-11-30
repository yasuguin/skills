# 写真の AI 臭さを消す（生成ツールだけで完結する手順）

写真・実写風の画像を作るときに毎回読む。外部の現像ソフトや別の AI での後処理は前提にしない。
効くのは「プロンプトの書き方」「生成画像を入力に渡して、同じ生成ツールに直させる 2 回目」「黒つぶれを抜く決まったトーン補正
（`scripts/photo_tone.py`。Gemini では `--photo`）」の 3 つ。
Gemini（`scripts/generate.py`）でも codex（GPT Image）でも同じ原則を使い、手段ごとの違いは末尾の節に置く。

## AI 臭さの正体（生成後の目視でもこれを探す）

- 彩度・コントラストが高く、紅葉や空が絵はがきのように鮮やか。夕焼けの金色の光（golden hour）が全カットに入る
- 暗部が真っ黒（0〜10 / 255）につぶれ、細部のコントラストがくっきりしすぎる。ふつうの写真は黒が濃いグレーに浮き、影の中も見える。
  プロンプトの「flatten the contrast」や 2 回目の「raise the black point」では 6 枚中 1 枚しか直らなかったので、トーン補正で直す
- 浅いボケで主役だけが浮く。主役が画面のど真ん中、左右対称、余白が整いすぎ
- 肌がつるつるで毛穴が無い。全員がカメラ目線でストックフォトのように笑う
- どこにも汚れ・使い込み・生活の雑多さが無い
- 看板・ラベル・駅名標の文字が実在しない字に崩れる
- 実在のブランドのロゴ（靴・ペットボトル・車）が勝手に入る
- GPT Image では、全体が黄色〜琥珀色にかぶる

## プロンプトの原則

1. **キーワードを並べず、撮った場面を文章で描写する。** Gemini の画像モデルは文章の流れを読む（Google の公式ガイド）。
2. **形容詞を使わない。** `beautiful` `stunning` `perfect` `amazing` `hyper-realistic` `ultra HD` `8K` `masterpiece` は、プラスチックのような質感を強める。代わりにカメラと光の事実を書く。
3. **撮り方を、普通の人が普通に撮った写真にする。** 次のどちらかを冒頭に置く。
   - スナップ: `A RAW everyday iPhone photo, standard 1x camera, NOT portrait mode, ordinary automatic exposure`
   - 取材写真: `A documentary photo taken by a magazine photographer on a 35mm lens at f/5.6`
   浅いボケ（f/1.8 など）と golden hour は既定にしない。光は `overcast soft daylight` `flat midday light` `light from the left window` のように、光源・方向・時間帯を具体的に書く。
4. **不完全さを具体的な言葉で入れる。** 「リアルに」ではなく、何が汚れていて何が置いてあるかを書く（下の被写体別の語彙）。
5. **構図を崩す。** `slightly off-center` `slightly tilted horizon` `part of the subject cut off by the frame edge` `ordinary eye-level angle`。
6. **否定は言い換えて書く。** 「no cars」より「an empty street」。それでも消したいものは文末に 1 文でまとめる: `Not retouched, no beauty filter, no HDR, no cinematic color grading, no oversaturated colors.`
7. **色は落ち着かせる。** `muted, true-to-life colors` `neutral white balance (around 5500K daylight)` `colors slightly faded like an ordinary phone photo`。
8. **文字は描かせない。** 看板・駅名標・ラベル・掛け紙は `blank` `no readable text` `the label is turned away from the camera` にする。文字はスライドやデザイン側で載せる。

## 被写体別の語彙

| 被写体 | 入れる言葉 |
| --- | --- |
| 駅・建物 | weathered wood, peeling paint, rust on the railing, a bicycle leaning on the wall, faded blank sign, cracked concrete platform edge, scattered dry leaves |
| 田舎の風景 | uneven terraces, muddy path, overgrown weeds, utility poles and wires, distant mountains fading into haze, overcast sky |
| 温泉・足湯 | uneven steam, wet stone with mineral stains, worn wooden bench with water marks, a plastic bucket, a towel left on the edge |
| 食べ物・酒 | slightly messy arrangement, a half-eaten portion, condensation on the bottle, scratches on the wooden table, paper napkin, label turned away |
| 町並み | parked cars or a delivery van, potted plants, a vending machine, power lines, ordinary passers-by in plain clothes |

## 人物

- 肌: `natural skin texture with visible pores, subtle skin unevenness, slight under-eye shadows, a little shine on the nose, flyaway hairs, subtle facial asymmetry`
- 表情と姿勢: `candid, mid-conversation, looking away from the camera, natural relaxed expression, not a posed smile`
- 服装: `ordinary clothes with realistic fabric wrinkles`
- 禁止: `Do not beautify, airbrush or perfect the subject. No porcelain skin, no glossy eyes.`
- 人数が多いと顔と手が崩れやすい。主役は 1〜2 人にし、他の人は背中か横顔にする。

## テンプレート

```text
A RAW everyday iPhone photo, standard 1x camera, NOT portrait mode, ordinary automatic exposure.
[誰が・何を・どこで を 1〜2 文。具体物を 2〜3 個]
[天気と光: overcast / flat daylight / 光源の方向と時間帯]
[不完全さ: 汚れ・置かれた物・使い込み を 2〜3 個]
Slightly off-center framing, ordinary eye-level angle, everything mostly in focus.
Muted, true-to-life colors, neutral white balance, slight sensor noise.
No readable text anywhere. Not retouched, no beauty filter, no HDR, no cinematic color grading.
```

## 2 回目: 生成画像を渡して直させる

1 回目にまだ鮮やか・つるつる・ロゴ入りなら、生成画像を渡して直させる。構図は変えさせない。Gemini では `-r` で渡す。
黒つぶれと階調はここでは直らないので、トーン補正に任せる（2 回目の出力にも `--photo` を付ける）。

```bash
uv run "$SKILL/scripts/generate.py" \
  "Keep the exact composition and subjects. Make it look like an unedited phone photo: lower the saturation, flatten the contrast, remove the golden glow, add slight sensor noise, add natural skin texture and pores. Do not add text." \
  -r first.png -o first-v2 -a <元と同じ比率> -d <出力先> --photo
```

実写の参考写真が手元にあれば、2 枚目の `-r` に渡して `Match the color and lighting of the second image` と書くと、色味をそろえられる。

## codex（GPT Image）で作るときの違い

- 色の指定に `no yellow or amber color cast` を足す。GPT Image は既定で暖色にかぶりやすい。
- 2 回目は、生成画像を入力画像として渡し、上の英文に `remove the warm yellow cast` を足して頼む。
- この原則と 2 回目の直し方は、worker のタスクファイルへ転記する（worker はこのファイルを読まない前提で書く）。
- 受け取った写真には、主 session が `uv run "$SKILL/scripts/photo_tone.py" <画像>`（`$SKILL` は SKILL.md の「Gemini の使い方」と同じ） をかけてから置く。

## 生成後の確認

Read で開き、上の「AI 臭さの正体」を 1 つずつ探す。複数の画像を同じ資料で使うときは、一覧にして色味と光がそろっているかを見る。

## 出典

- Ultimate prompting guide for Nano Banana（Google Cloud Blog）: https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana/
- Gemini image generation best practices（Google Cloud）: https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/capabilities/gemini-image-generation-best-practices
- Image generation（Gemini API）: https://ai.google.dev/gemini-api/docs/interactions/image-generation
- X の実践者の投稿（2026 年。Grok の検索経由で集めたもので、投稿そのものは開いて確かめていない）: iPhone の RAW 指定は Kel_vinleven https://x.com/Kel_vinleven/status/2098353002935398442 、形容詞を避けるのは MimiTheDesigner https://x.com/MimiTheDesigner/status/2061682421938946450 と MikeAccolade https://x.com/MikeAccolade/status/2112830870360932526 、肌の語彙は MimiTheDesigner https://x.com/MimiTheDesigner/status/2061681964155904056 、日本語のスマホ写真の指定は moburin01 https://x.com/moburin01/status/2112652598394408993 、肌の補正を残す編集は abs_crea8or https://x.com/abs_crea8or/status/2114397335316836788
