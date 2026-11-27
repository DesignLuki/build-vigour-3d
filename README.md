# Build Vigour 3D

一个用于制作、修复和交付 3D 数字孪生的 Codex skill。支持建筑、园区、机房等真实空间，也支持把已有 GLB 接入业务大屏。

**[查看中文说明与灰模四视图](https://designluki.github.io/build-vigour-3d/)** · [在线体验园区 Demo](https://designluki.github.io/build-vigour-3d/campus/) · [下载 v1.0.0 安装包](https://github.com/DesignLuki/build-vigour-3d/releases/download/v1.0.0/build-vigour-3d-1.0.0.zip)

## 安装与调用

解压 Release 中的安装包，将含 `SKILL.md` 的 `build-vigour-3d` 文件夹放到 `~/.codex/skills/`。如果自定义了 Codex 主目录，使用其 `skills/` 目录。在新会话中输入：

```text
$build-vigour-3d 我有一个已验收的园区 GLB，请把它接入现有大屏。点击楼栋显示对应设备，点击告警定位回模型。
```

| 工作起点 | 交付范围 |
|---|---|
| 新建或修复场景 | 按空间资料确认灰模，核对布局、尺度和近景。局部修复沿用现有基线。 |
| 已有模型 | 沿用宿主框架，为模型交互根绑定设备与测点，验证拾取、数据和告警。 |
| 从资料做到部署 | 复用一份 SPEC，确认布局，细化模型，接入页面，解压交付包后从目标入口验收。 |

新需求先确认 SPEC。工具依任务选用，灰模模板使用 Node 和 npm，空间检查使用 Blender 或 Python 对应依赖。

## 随包资料

- [Skill 主入口](build-vigour-3d/SKILL.md)
- [59 条踩坑检查](build-vigour-3d/references/field-checks.md)
- [模型与业务对象的交接](build-vigour-3d/references/model-bindings.md)
- [验收用例与范围](verification/README.md)

仓库中 `build-vigour-3d/` 是安装目录，`docs/` 是 GitHub Pages 网页源码。
