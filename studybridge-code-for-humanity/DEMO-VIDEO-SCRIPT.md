# StudyBridge 演示视频脚本（≤3 分钟，英文）+ 本地合成方案

截止 2027-01-15 20:00 北京时间；有效提交有参赛证书。草稿视频已本地合成：
`demo-video-draft.mp4`（截图+烧录字幕、无配音、标 DRAFT，不公开上传）。
正式版：按下面逐秒稿录英文配音（本人录或 TTS），替换草稿音轨即可。

## 逐秒稿（总长约 2:30）
- 0:00–0:20 画面：01-home。旁白："I'm a big-data student in Hunan, preparing for China's postgraduate exam mostly on my own. When I get a question wrong, nobody tells me why — so I make the same mistake for months. StudyBridge fixes that."
- 0:20–0:45 画面：点 Try a sample mistake → 02-diagnosis。旁白："Paste one wrong question. StudyBridge diagnoses the cause — concept gap, calculation slip, misread, or missing method — in one encouraging sentence. This is the labelled offline sample mode: no key, no account, no network."
- 0:45–1:25 画面：03-practice 三题作答。旁白："Then three prescription questions on the same weak spot. Hint first, solution only after you try — that is where learning happens."
- 1:25–1:55 画面：04-dashboard。旁白："Finish, and it schedules your review: tomorrow if shaky, in seven days if mastered — the 1, 3, 7-day spaced-repetition rhythm. The dashboard shows weak spots by subject, so progress is visible."
- 1:55–2:20 画面：回首页+大字/高对比切换。旁白："Built for low-resource reality: one HTML file, works offline on a shared phone, large-text and high-contrast modes, and optional live AI with your own DeepSeek key, stored only in your browser."
- 2:20–2:30 收尾字幕卡。旁白："StudyBridge — every wrong answer becomes a bridge to the right one. Thank you."

## 本地合成步骤（已用此法做草稿）
1. 截图：screenshots/01–04（headless Chrome 真渲染，脚本化流程）。
2. PIL 把每张图居中放 1920×1080 深色画布，底部烧录对应旁白字幕 + DRAFT 标。
3. ffmpeg concat 按分镜时长拼 H.264 MP4（libx264，25fps）。
4. 正式版：录配音 WAV → ffmpeg 混音替换静音轨 → 核时长 ≤3:00、响度约 -14 LUFS → 上传 YouTube（公开或不列出按 Devpost 要求）→ 链接回填提交表。上传前过二审、等主代理确认。
