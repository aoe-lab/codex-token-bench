# codex-token-bench

[English](README.md)

有几个很火的插件，说能帮编程 agent 省 token。这个脚本把其中三个装到 Codex CLI 上，让每一组做同样的几个小活，然后看两件事：花的钱少了没有，活还做不做得对。

## 结果（2026-12-29）

跑了 60 次，模型 `gpt-6.2-sol`，中等思考档，Codex CLI 0.180.0。**在这三个小活上，三个插件都看不出能省 token。60 次的活全都做对了。**

三个活各做一遍算一轮，取 5 轮的中位数，和什么都不装（`stock`）比：

| 装了什么 | 总 token | 按 API 价算 | 用时 | 看得出差别吗 |
|---|---|---|---|---|
| `caveman` | 少 5% | 少 4% | 多 4% | 看不出，范围有重叠 |
| `rtk` | 多 7% | 少 5% | 多 9% | 看不出，范围有重叠 |
| `context-mode` | **多 15%** | 多 3% | **多 37%** | **看得出，更费也更慢** |

每次只跑一两分钟。长会话、别的模型、别的思考档，结果可能不一样。带最低和最高值的完整表格见 [results/main.md](results/main.md)，每次运行的事件和代码改动在 `results/raw/`。

### 不装插件，换个模型呢？

同一天又跑了 12 次，不装插件，模型 `gpt-6.3-astra`，中等思考档，12 次全做对。三个活各做一遍算一轮，取中位数，括号里是最低和最高的一轮：

| 模型 | 轮数 | 总 token | 按 API 价算 | 用时 |
|---|---|---|---|---|
| `gpt-6.2-sol` | 5 | 364,029（302,469 到 368,761） | $0.15（$0.14 到 $0.16） | 169 秒（158 到 197） |
| `gpt-6.3-astra` | 4 | 231,448（204,976 到 254,180） | $0.38（$0.35 到 $0.40） | 127 秒（104 到 148） |

Astra 用的 token 少，但单价是 Sol 的 4 倍，同样的活按 API 价算大约贵到 2.5 倍。用 ChatGPT 套餐的话，两个模型每次用掉的 5 小时额度差不多：Astra 12 次用掉 8 个百分点，Sol 前 32 次用掉 23 个百分点（试跑加正式跑，含装插件的组）。额度只显示到整数；Sol 后面的运行掉得更快，原因没找到。完整表格见 [results/astra.md](results/astra.md)。

### 版本

| 组 | 版本 | 怎么装的 |
|---|---|---|
| `stock` | 无 | 什么都不装 |
| `caveman` | [5.1.0](https://github.com/JuliusBrussee/caveman) | `npx github:JuliusBrussee/caveman#v5.1.0 -- --only codex` |
| `rtk` | [1.4.0](https://github.com/rtk-ai/rtk) | 下载发布的程序并核对校验和，再运行 `rtk init -g --codex` |
| `context-mode` | [2.2.25](https://github.com/mksglu/context-mode) | `codex plugin marketplace add`、`codex plugin add`，再运行 `context-mode setup --agents codex` |

都是作者给 Codex 的默认装法。其他条件四组一样：模型、思考档、提示词、项目、`PATH`。

## 怎么跑

需要 macOS 或 Linux、Python 3.9 以上、Node.js 24.15 以上、git、curl，以及已经登录的 Codex CLI。

```sh
python3 bench.py dry-run                       # 几秒钟，不调用模型
python3 bench.py run --batch pilot --runs 1    # 试跑 12 次：能不能跑通，要用多少
python3 bench.py run                           # 正式跑 60 次
```

**后两条会用掉你自己的 Codex 额度。** 出现下面任何一种情况就会停：这一批用掉了每周额度的 15%（`--max-weekly`），某个额度窗口用到了 90%（`--max-window`），或者 Codex 提示到了上限。再运行同一条命令，会从停下的地方接着跑。

```sh
python3 bench.py run --arm stock --arm rtk --task fix-bug --runs 3
python3 bench.py run --batch other --model gpt-6.3-astra
python3 bench.py report --batch pilot
```

## 三个活

| 任务 | agent 要做什么 | 怎么判对错 |
|---|---|---|
| `fix-bug` | 发票每行的折扣加起来不等于总折扣，找出原因并修好 | 用大约 400 张生成的发票，对照事先说好的取整规则 |
| `add-feature` | 给记账小工具加一个 `export` 命令，能导出 CSV 和 Markdown | 换一份数据运行这个命令：引号、换行、`\|`、空月份、错误输入，还有原来的命令 |
| `long-log` | 夜里的导入出了错。从 12,000 行日志里找到原因，改好代码，跑一套输出很多的测试，并报告哪些记录错了 | 四个答案、代码改得对不对、测试有没有被改动 |

项目都是为这次测试编的。检查脚本是 `tasks/*/check.py`，不在 agent 干活的目录里。干跑模式会证明每个检查都不放过没改的项目，也都认可标准答案；没有安装 pytest 时会跳过 `long-log`。

## 怎么量

- 每次都用全新的项目目录，`HOME` 和 `CODEX_HOME` 也从这一组装好的样子重新复制，前一次不会影响后一次。
- 每一轮内部顺序打乱，最多同时跑两个。
- token 数用 Codex 自己报的。缓存命中的输入比新输入便宜很多，只看总数会误导，所以报告还按 [OpenAI 官方 API 价](https://developers.openai.com/api/docs/pricing)（2026-12-28 读取）折算成钱。
- 表里给中位数，以及最低和最高的一次。**两组的范围有重叠，报告就写 “no visible difference”（看不出差别）。**
- 每次运行都会记下插件生效的迹象，例如它的规则出现在会话里，或者它的工具被调用过。

## 你的文件

- 不写 `~/.codex`、`~/.claude`、`~/.agents` 和 shell 配置，也不做全局安装。四组环境都放在系统临时目录的 `job-state` 文件夹里（可以用 `BENCH_STATE` 换位置），用完删掉就行。
- 登录文件只做链接，不复制。如果 Codex 把链接换成了真文件，脚本会停下，什么都不删，因为那个文件里可能是你最新的登录信息。
- `results/` 里有每次运行的事件和代码改动。路径、用户名、主机名和邮箱会先去掉，但公开之前请自己再看一遍。
- 插件是别人写的代码，用你的权限运行，装之前请先看看。

## 局限

- 只有三个小活、一个思考档，插件只在一个模型上测过。很长的会话可能不一样。
- 四组都关掉了 ChatGPT 应用（`--disable apps`），免得你连接的账号混进测试。
- 新的 hook 平时要在 `/hooks` 里手动信任一次。脚本做不了这一步，所以四组都加了 `--dangerously-bypass-hook-trust`。
- Codex 默认在自己的 `workspace-write` 沙箱里运行命令。外面已经有一层沙箱时它用不了，要改成 `--sandbox danger-full-access`。报告会写明用的是哪一种。
- rtk 会精简 `pytest`、`cat`、`grep`、`ls`、`git` 等命令的输出，但不处理 `python3 -m unittest` 和 `sed`。能省多少，要看模型用了哪些命令。

MIT
