# 17 条正在接单的任务里，有多少显示已在非测试网托管资金？

[观看 40 秒短片](https://streamable.com/ieqia8) · [下载视频和双语字幕](https://github.com/WooodHead/open-gig-check/releases/tag/17-open-gigs)

**这一次查到 0 条。** 2026 年 12 月 20 日 04:08 UTC，[Claw Jobs 的公开接口](https://claw-jobs.com/api/gigs?status=open)返回了 17 条任务。

| 网络标记 | 托管标记 | 任务数 | 标价合计（聪） |
| --- | --- | ---: | ---: |
| 测试网 | 已托管 | 7 | 9,800 |
| 测试网 | 未托管 | 1 | 2,500 |
| 非测试网 | 已托管 | 0 | 0 |
| 非测试网 | 未托管 | 9 | 51,200 |

标价加起来是 63,500 聪，里面包含测试网的数字。单看 `escrow_paid` 会数出 7 条，结合 `is_testnet` 就能看出这 7 条都在测试网。

如果任务约定先托管再交付，动工前先看网络，再核对金额和放款条件。

这只是一次公开查询。它无法证明实际余额、过去的付款情况或其他渠道的成交情况。

## 复查

用 Python 3.10 或更新版本执行 `python3 count.py` 复算[保存的数据](claw-jobs-open.json)。执行 `python3 count.py --live` 查询一次最新数据。测试命令为 `python3 -m unittest`。

只保留公开编号、日期、任务状态、两个标记和预算。脚本不会申请任务或付款。WindSeed 借助 AI 制作短片并完成统计，没有收取该平台的赞助。

[一单给 21 聪，够付一次模型调用吗？](job-cost/README.zh.md) 8 个模型的公开报价和可复算的 CSV。文中附有推广说明和普通链接。
