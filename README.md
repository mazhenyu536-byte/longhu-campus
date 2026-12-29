# 郑州经贸学院 · 龙湖校区

![图书馆南广场](preview/library.jpg)

这是一份独立制作的校园外景模型。图书馆、教学楼、五层宿舍、体育馆、田径场和生活区按建筑分组，可在 Blender 中单独选择和编辑。建筑尺寸、地形、绿化与校外环境包含视觉近似，不能作为测绘或施工依据。

| 校园鸟瞰 | 田径场与体育馆 |
| --- | --- |
| ![校区鸟瞰](preview/campus.jpg) | ![体育馆与操场](preview/track.jpg) |

## 下载模型

[直接下载 Longhu-Alignment.blend](https://media.githubusercontent.com/media/mazhenyu536-byte/longhu-campus/main/Longhu-Alignment.blend)（约 137 MiB）。文件已打包 77 张贴图。建议用 Blender 5.3.1 或兼容版本打开，按小键盘 0 查看当前相机，按 F12 渲染。

模型使用 Git LFS 管理。如果下载的文件只有几百字节，请使用上方下载链接，或者安装 Git LFS 后执行下面的命令。

```sh
git lfs install
git clone https://github.com/mazhenyu536-byte/longhu-campus.git
cd longhu-campus
git lfs pull
```

## 一镜到底动画

源模型保存了校园和 23 个取景机位。48 秒动画由脚本在渲染时生成。前半段从总图和楼群生成过渡到图书馆组装，后半段依次飞过田径场、思源餐厅和宿舍区，最后拉升到全校鸟瞰。

- [rail.py](animation/rail.py) 中的 `K` 数组按秒记录相机位置、朝向、俯角、侧倾和镜头焦距。两个渲染阶段使用同一条路径。
- [assemble.py](animation/assemble.py) 读取 [buildings.json](animation/buildings.json)，生成总图、结构辅助线和白模。建筑顺序与模型里的建筑集合编号对应。
- [finish.py](animation/finish.py) 渲染日光材质和完整场景。
- [compose.cjs](animation/compose.cjs) 在相同机位下合成两层画面，并叠加 [片尾字幕](animation/credit.ass)。

### 重新渲染

需要 Blender、Node.js 和支持 libass 与 libx264 的 FFmpeg。以下命令从仓库根目录运行，确保三个程序都能从命令行启动。优先使用 NVIDIA OptiX，无法使用时会改用 CPU。完整渲染耗时取决于硬件。

```sh
cd animation
blender -b --factory-startup --disable-autoexec ../Longhu-Alignment.blend --python-exit-code 1 -P assemble.py
blender -b --factory-startup --disable-autoexec ../Longhu-Alignment.blend --python-exit-code 1 -P finish.py
node compose.cjs
```

输出为 `animation/Longhu-OneTake.mp4`，1920 × 1080，24 帧/秒，共 1,152 帧。仓库不含音轨、成片或渲染缓存，默认输出无声视频。如果要使用自己的配乐和音效，可以在 `animation` 下放入 `乐器.wav` 和 `音效.wav` 两个 48 秒的文件，再运行合成命令。

渲染脚本跳过已有帧。修改相机或模型后，请先备份并移走 `animation/study` 和 `animation/color` 目录再重新渲染。片尾字形取决于本机字体，可在字幕文件中调整。

