# 生成简报：第一章《剑醒》

- 目标范围：`ch01` 的三场（`ch01-s01`–`ch01-s03`）。
- 目标字数：600–900 汉字；实际 **669 汉字**（`text_stats.py`：正文 876 个字符、不含标题；含标题共 886 个字符）。
- POV/时态：第一人称限知、过去时。
- 使用的包：
  - `examples/generated-demo-chapter/outline.json`（`layer=chapter`，场景级）
  - `examples/generated-demo/language.json`
  - `examples/generated-demo/texture.json`
  - `references/anti-ai-flavor.md`（自查）
- 硬约束：不改变 ch01 之后的事件；不让人物知道当前锚点之外的信息；章末钩子指向 ch02 的“门环的记忆”；不复用既有作品。

## 最小局部补全

- 用“房东委托清点旧宅”给林墨一个进入旧宅的具体理由；不改变 outline 的场景目标或人物关系。
- 木匣内的“暂存”签纸、铜锈、旧宅灰味等是场景内的新细节，不是新设定；不改变后续因果。
- 剑灵的台词按 `language.json` 与 `texture.json` 的短断言、回避和未说完处理，没有新增主要人物。

## 未定项

- 青槐的名字在正文中尚未说出；后续可出现。
- 门环的具体来历留给 ch02；本章只做钩子，不解释。
