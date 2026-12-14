# KKD Growth Reactor

**English** · [简体中文](./README.zh-CN.md)

A Codex skill and offline simulator for choosing the next growth experiment. Compare the cost of acquiring more visitors with the value of improving conversion, retention or referrals.

[Download the skill](./kkd-growth-reactor-skill.zip) · [Offline workbench](./workbench.html) · [Original kit](./growth-reactor-kit.zip) · [Changelog](./CHANGELOG.md)

```mermaid
flowchart LR
    A[Reach] --> B[Leads] --> C[First orders] --> D[Repeat purchases]
    D --> E[Referrals] --> A
```

## Install in Codex

1. Sign in with access to this private repository. Open the skill ZIP above and choose **Download raw file**. **Code → Download ZIP** downloads the entire repository.
2. Extract the folder containing `SKILL.md` into `~/.agents/skills/` for your account or `.agents/skills/` at your project root for one project. Choose one location.
3. In Codex, enter `$kkd-growth-reactor-skill` and try the example below. The source instructions are in Chinese. Ask for the response in your preferred language.

For a first installation on macOS or Linux, with the ZIP in Downloads, run

```sh
mkdir -p "$HOME/.agents/skills"
unzip -n "$HOME/Downloads/kkd-growth-reactor-skill.zip" -d "$HOME/.agents/skills"
test -f "$HOME/.agents/skills/kkd-growth-reactor-skill/SKILL.md" && echo "Skill file found"
```

The command skips existing files. Back up an older installation before upgrading. If the skill is missing, check for a duplicated folder level and restart Codex. See the [Codex skills guide](https://developers.openai.com/codex/skills/).

## Choose your tool

| Goal | What to use |
| --- | --- |
| Analyze a business in Codex | Install the skill below and describe your funnel |
| Explore a 12-month projection | Download [workbench.html](./workbench.html) using **Download raw file** and open it locally. The Chinese interface stores settings in the browser |
| Customize the original application or use DeepSeek Harness | Extract the [original kit](./growth-reactor-kit.zip). Its README covers the plugin, source files and build scripts |

## Try a growth decision

> $kkd-growth-reactor-skill Reply in English. We spend CNY 6,000 per month on ads for 10,000 unique visitors. Five percent become leads and 4% of leads buy. Our first order averages CNY 500 with a 60% gross margin. Ignore repeat orders and referrals. Compare buying 20% more visits at the same unit cost with raising lead capture to 6% at fixed spend. Propose a 48-hour test.

| Monthly result | Baseline | 20% more visits | Capture rises to 6% |
| --- | ---: | ---: | ---: |
| Leads | 500 | 600 | 600 |
| First orders | 20 | 24 | 24 |
| Ad spend (CNY) | 6,000 | 7,200 | 6,000 |
| First-order gross profit less ad spend (CNY) | 0 | 0 | 1,200 |

Both options add four orders. Better capture creates CNY 1,200 of monthly headroom for implementation costs **if lead quality holds**. If the close rate falls to 3.33%, the order advantage disappears.

Split visitors from the same channel randomly and change only the required form fields. Compare qualified leads per 100 visitors after 48 hours. Recheck gross profit per 100 visitors after both groups have had the same time to buy. Extend the test if the sample is too small.

## Model scope

The kit includes five examples covering SaaS, courses, consumer brands, marketplaces and B2B services, plus 12 strategy profiles and eight experiment templates. Treat benchmarks as assumptions. The model omits some operating costs. Use anonymized inputs and validate results over a full sales cycle. The skill does not launch ads or contact customers.

## Maintain and verify

[Skill instructions](./SKILL.md) describe the review process. The [model specification](./contract.md) explains projections and weights. [Scenario data](./data.json) contains the examples. Paths starting with spec/ refer to the original kit.

Verification checks the source archive against its manifest, compares the workbench and data copies, and checks the skill package. Update the original kit and its manifest together if the workbench changes. References to authors and books identify sources and do not imply endorsement.

Run these commands at the repository root with Python 3. The second command replaces the ZIP after validating the new package.

```sh
python3 verify.py
python3 verify.py --build
```

Update both READMEs and the [changelog](./CHANGELOG.md) together. Report issues with the version, anonymized input, expected result and actual output in [GitHub Issues](https://github.com/cardos369-png/kkd-growth-reactor-skill/issues).
