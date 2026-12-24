# ADR-0002：官方 lifecycle 与 catalog state

- 状态：Accepted
- 日期：2026-08-02
- Next review：2027-03-24（#480 于 2026-12-24 复审全部 31 个 component）

版本/lifecycle 结论逐组件通过 Context7 的 upstream/official documentation 获取，再对
Ubuntu、Windows、PostgreSQL、SQLite、NGINX 和 release metadata 做官方页面 readback。
每条 component 保存 source URL、retrieved/review date 与兼容性证据。

官方未发布固定 EOL 时，`support_end`/`eol` 保持 `null`，并用季度 `review_by` 阻止陈旧结论；
绝不把平台复审日期伪装成 upstream support promise。Legacy Prisma 5 的 sunset 日期明确是
AISoftPlatform exception deadline。发现来源冲突时，以产品 lifecycle/source release metadata
为主，候选保持 `prohibited`，直到兼容测试与 soak 证据通过独立 Change。

2026-12-24 复审补充（#480）：

- 目录与全部来源使用同一个 `review_by`，等于最早一条复核日加 90 天。此前来源比目录早一个月到期，2026-11-03 起
  校验先因来源过期失败，而目录日期看起来还有效。
- EF Core 10 的来源冲突按上面的规则处理：EF Core 版本页写 2028-11-10，.NET 产品生命周期页、支持政策页和发布元数据
  写 2028-11-14，取 2028-11-14。Npgsql EF provider 跟随。
- Legacy Prisma 5 的 `migrate_by` 2026-11-02 已过，不可能再有合法的新例外。
