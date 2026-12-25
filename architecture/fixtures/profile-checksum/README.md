# #287 历史 profile fixtures

- before-prose.json：Git 对象 6121838e05f1daefea5a8bb0679b4f906243432b 的 linux-node-sqlite-v1 profile。
- after-prose.json：Git 对象 97b09a7a7db4ce079cb6779ba47df4a1d6b55919 的同一 profile。

- project.json：提交 bea0489f76acbaf5eff1d4a8db1edc21f909dc2f 的 fixtures/valid/node-sqlite-native-project.json，
  是 catalog 2026.09.0 仍为当前 revision 时的合成 declaration（#480）。

三份内容保持对应 Git 对象字节，以后不随 catalog 升级。两份 profile 只有 compatibility_rules 最后一项说明不同。
三份都固定 catalog 2026.09.0，测试对照 catalog-releases/2026.09.0/ 并使用其复审期内的日期，
不声称是 SFM 历史 declaration 或部署证据。
