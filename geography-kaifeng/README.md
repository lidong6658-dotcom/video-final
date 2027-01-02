# 地理类视频代码（样板：《开封地下，为什么叠着六座古城？》）

2027-01-02 存档。只有代码和字幕数据；图片、视频、录音、地图中间数据和模型没有放进来。

## 放回原位
代码里写的是绝对路径，用之前把各文件夹原样复制到 `/home/claude/` 下。

    cp -r geography-kaifeng/* /home/claude/

依赖：python3、numpy、opencv-python-headless、numba、pillow、soundfile、onnxruntime、requests、sherpa-onnx（字幕对齐）、ffmpeg。

## 各文件夹
| 文件夹 | 作用 |
|---|---|
| `geo/` | `tiles.py` 下载高程和卫星瓦片；`shots.py` 等是谷歌地球镜头 |
| `gold/` | 金边立体地图底座（`terrain.py`、`terr2.py`、`kf.py`、`kc.py`）和黄河改道动画（`gmap.py`） |
| `v2/` | `stage2.py` 立体地图引擎；`film2.py` 河道数据和剖面镜头；`asr*.py`、`mksubs.py` 字幕对齐；`subs.json` 双语字幕 |
| `depth/` | `dep*.py` 估计图片深度；`film3d.py` 图片变立体镜头 |
| `v3/` | 最终成片：`film3.py` 前 1 分钟，`rest.py` 其余镜头，`run.sh` 分段渲染，`fin.py` 合成，`sfx*.py` 音效 |
| `film/` | `lib.py` 公用文字、字幕、缓动函数；其余为早期版本，部分仍被引用 |
| `cover/` | `c10.py` 是最终封面，依赖同文件夹其他脚本 |
| `map/` | 早期卫星地图版，留作参考 |

## 没放进来、重跑时要补的
- 高程与地图数据：先跑 `gold/terrain.py`、`terr2.py`、`kf.py`、`kc.py` 重新生成
- 深度模型：Depth Anything V2 的 ONNX 文件，放到 `depth/da.onnx`
- 语音识别模型：sherpa-onnx SenseVoice（2024-07-17），放到 `voice/`
- 字体：WDXL Lubrifont SC、Ma Shan Zheng 等开源字体，放到 `fonts/`
- 场景图 `kaifeng_film/in/`、首帧图 `kaifeng_film/in2/`、AI 视频 `kaifeng_ai/got/`、实拍 `mat/`、录音：在用户的云盘和素材包里

## 换新一期
- 通用、可直接用：`geo/tiles.py`、`v2/stage2.py`、`gold/` 的着色方法、`depth/`、`film/lib.py`
- 每期要重写：`v3/film3.py`、`v3/rest.py` 里的镜头，`v2/subs.json`，地图范围和河道坐标

## 注意
- 渲染时不要让两个进程写同一段，会损坏文件；`run.sh` 的参数 0、1 分别渲染交错的段
- `fin.py` 里的分段表是开封这期的，新一期要改
- 渲染完逐段核对帧数，再用 ffmpeg freezedetect 查有没有卡住的画面
