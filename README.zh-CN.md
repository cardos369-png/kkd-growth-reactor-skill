# KKD 增长反应堆

[English](./README.md) · **简体中文**

**本周应该多买流量，还是先提高留资率？** 用同一组经营数据比较不同方案，估算新增毛利，选出一个能在 48 小时内启动验证的实验。

[下载 Codex 技能](./kkd-growth-reactor-skill.zip) · [下载离线工作台](./workbench.html) · [完整原始套件](./growth-reactor-kit.zip) · [更新记录](./CHANGELOG.md)

```mermaid
flowchart LR
    A[触达] --> B[留资] --> C[首单] --> D[复购]
    D --> E[转介绍] --> A
```

## 选择使用方式

| 需求 | 入口 | 使用方法 |
| --- | --- | --- |
| 在 Codex 里分析自己的业务 | [kkd-growth-reactor-skill.zip](./kkd-growth-reactor-skill.zip) | 解压安装后输入 `$kkd-growth-reactor-skill` |
| 拖动参数，比较 12 个月的情景 | [workbench.html](./workbench.html) | 点击 Download raw file 保存 HTML，双击用浏览器打开。数据保存在本地浏览器中 |
| 使用 DeepSeek Harness 插件或修改工作台 | [growth-reactor-kit.zip](./growth-reactor-kit.zip) | 解压后查看原包 README 和 plugin/。包含插件源码、构建脚本和原始规范 |

仓库为私有。请登录有访问权限的 GitHub 账号，打开对应文件后选择下载原始文件。GitHub 的 **Code → Download ZIP** 会下载整个仓库。

## 安装 Codex 技能

把解压出的 `kkd-growth-reactor-skill` 目录放入用户级 `~/.agents/skills/`，或指定项目的 `.agents/skills/`。只选一个位置。macOS 和 Linux 用户首次安装可运行以下命令。

```sh
mkdir -p "$HOME/.agents/skills"
unzip -n "$HOME/Downloads/kkd-growth-reactor-skill.zip" -d "$HOME/.agents/skills"
test -f "$HOME/.agents/skills/kkd-growth-reactor-skill/SKILL.md" && echo "已找到技能入口"
```

已有同名目录时先备份并核对版本，以上命令会保留旧文件。若未识别，请检查目录是否多嵌套一层，重启 Codex 后再试。参见 [Codex 技能文档](https://developers.openai.com/codex/skills/)。

## 试一次增长诊断

> $kkd-growth-reactor-skill 我经营一家课程工作室，每月广告花费 6,000 元，带来 10,000 名独立访客，留资率 5%，留资后首单成交率 4%，首单客单价 500 元，毛利率 60%。暂不考虑复购和转介绍。请比较两个方案：按相同单价多买 20% 流量，或保持投放不变把留资率提高到 6%。给我一个 48 小时实验。

### 示例结果

| 指标 | 当前 | 访客增加 20% | 留资率提高 1 个百分点 |
| --- | ---: | ---: | ---: |
| 留资人数 | 500 | 600 | 600 |
| 首单人数 | 20 | 24 | 24 |
| 投放成本 | ¥6,000 | ¥7,200 | ¥6,000 |
| 首单毛利减投放 | ¥0 | ¥0 | ¥1,200 |

两个方案都多出 4 单。若新增线索质量不变，优化留资每月最多可多承担 1,200 元改造成本，超过这个数就会抵消首单收益。

**先验证线索质量。** 随机平分同渠道访客，只改变表单必填项数量。48 小时先看每百名访客留下的有效线索数，随后按同一成交窗口核对每百名访客的首单毛利。若留资率升到 6%，但留资后成交率降到约 3.33%，新增订单优势就会消失。样本量不足时继续观察。

## 模型与适用范围

工作台提供 SaaS、知识服务、消费品牌、双边平台和 B2B 五套样板，配有 12 组策略和 8 个实验剧本。按触达、留资、首单、客单与复购、转介绍五个环节比较机会。

- [技能指令](./SKILL.md) 定义如何追问数据、选择优先项和设计实验。
- [模型契约](./contract.md) 解释静态估值、12 个月递推、权重及页面行为。[数据文件](./data.json) 包含样板、策略和剧本。契约所述的 spec/ 目录位于原始套件内。
- 样板基准和策略增幅均为模型假设。推演金额未扣除全部经营成本。请用脱敏数据替换样板，并按实际成交周期复核。技能不会自行联系客户或启动投放。

## 维护与反馈

在仓库根目录运行 `python3 verify.py`，校验原始套件清单、工作台、模型数据与技能包。修改技能指令后运行 `python3 verify.py --build` 重建安装包。若修改工作台，请先同步更新原始套件及其清单，再替换仓库中的对应副本。

在 [Issues](https://github.com/cardos369-png/kkd-growth-reactor-skill/issues) 反馈问题时，请附使用方式、脱敏输入、预期和实际结果。原套件中的人名和书名仅标注观点来源，不代表本人背书。
