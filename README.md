# Fade Guide Map · 龙腾世纪：起源｜影界地图指南

[打开互动攻略地图](https://imbadboygg.github.io/dao-fade-guide-map/) · [在 Nexus Mods 下载简中版或英文版](https://www.nexusmods.com/dragonage/mods/7142)

在影界迷路了，或是还差最后一点属性？按 **M** 对照房间轮廓，沿着编号找路。六张地图覆盖四种变身、成对的通道、各岛首领和 **21 点永久属性**。网页和游戏内模组可以单独使用，也可以搭配使用。

## 网页版 · 按步骤找房间

![互动攻略地图，左侧为可缩放的原版底图，右侧为路线步骤和永久属性清单](docs/web_preview.jpg)

1. **选行程。** 从头攻略就点第 0 站「委斯豪普」。已经在影界的玩家可以直接选当前岛屿，再切换第一次探索或回访路线。
2. **找通道。** 点击编号步骤自动聚焦房间。紫色虚线连接鼠洞，青色虚线连接灵体门。滚轮缩放、拖动平移，点「全景适配」回到整张地图。
3. **核对收集进度。** 完成步骤和拾取属性分开勾选。浏览器允许本地存储时，会在本地保留进度。网页不会读取游戏存档。

| 力量 | 灵巧 | 意志 | 魔力 | 机智 | 体质 | 合计 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 4 | 4 | 2 | 5 | 2 | **21** |

**离线使用**　单独保存 [index.html](index.html)，用浏览器打开即可。六张底图、SVG 标注、脚本和样式都在文件内，无需构建或访问外部 CDN。GitHub Pages 可直接使用仓库根目录作为发布源。

## 游戏内模组 · 按 M 查看标注

[Fade Guide Map 1.0 · Nexus Mods](https://www.nexusmods.com/dragonage/mods/7142) 提供简体中文和英文两个版本。每版含六张标注好的 `.dds` 小地图。进入对应区域后自动驱散迷雾，属性仍需亲自拾取，拾取后标记会保留。

| 碎片法师 · Mage Asunder | 暗裔入侵 · Darkspawn Invasion |
| :---: | :---: |
| ![碎片法师的楼梯、通道与属性点标注](docs/mod_minimap_mages.jpg) | ![暗裔入侵的鼠洞、重门与属性点标注](docs/mod_minimap_darkspawn.jpg) |

### 安装与卸载

随包说明对应《Dragon Age: Origins》Steam Ultimate Edition 1.05。请从 Nexus Mods 下载模组，仓库中的 JPG 仅供预览。

1. 退出游戏。简中包和英文包二选一，解压到 `Documents\BioWare\Dragon Age\packages\core\override\`。
2. 确认六张 DDS 直接位于 `override\FadeGuideMap\` 内。读档并进入相应区域。若存档位置已在影界且迷雾仍在，传送至另一座岛再返回。
3. 卸载时先退出游戏，仅删除 `FadeGuideMap` 文件夹。存档中已揭开的区域可能仍然可见。

### 自动驱雾与兼容性

基于 BioWare Eclipse 引擎自研的区域脚本 `zjh_fadeguide_rev.ncs` 通过 `prcscr_zjh_fadeguide.gda` 注册，只在六张标注地图触发。注册表使用 **1605401–1605406** 行号。其他 PRCSCR 模组避开这些行号和同名脚本即可共存。请勿叠加替换同一张小地图或控制同一区域迷雾的模组。`Skip the Fade` 会跳过这些区域。

完整安装说明见 [随包中英双语说明](docs/MOD_README.txt)。

## 本地校验

在仓库根目录运行以下命令，仅需 Python 3 标准库。

```sh
python -m unittest discover -s tools -p "test_*.py" -v
```

测试会核对离线资源、私人路径、六张底图、属性分布、十个行程及文档链接。若本机有 Node.js，还会自动执行 `node --check`。网页预览图尚未生成时，仅该图片允许缺失。

## 非商业玩家二创声明

本项目由玩家制作，仅供非商业攻略交流与展示。游戏名称、商标、原版地图及相关素材的权利归各自权利人所有。本项目与 BioWare、Electronic Arts 无官方关联。
