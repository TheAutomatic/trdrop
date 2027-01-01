# TRDrop v2 帧率与帧时间计算修复计划

> **分支**：`fix/fps-calculation`（基于 `v2.1` 分出，与上游 PR #158 隔离）  
> **状态**：设计方向已确认，等待真实 Xbox 内录样本验证参数后再正式开工

---

## 1. 目标范围与主力素材定位

本分支与 `v2.1`（PR #158，保持不改核心算法的承诺）严格隔离，专注于把 `v2` 的帧率与帧时间计算做到**数学正确 + 实测准确**。

- **主力支持素材**：
  1. **游戏机内录**（Xbox Series X|S、PS5 等主机原生录制的中高质量 H.264/HEVC/VP9 视频，含 59.94 fps 与偶发轻度 VFR）。
  2. **OBS / 采集卡常规高质量录制**（非无损，如 CQP 16–20 / 高码率 H.264·HEVC，CFR 60/59.94/120 fps）。
  3. **无损录制**（通过预设档位继续兼容）。
- **明确不做过度妥协的场景**：
  - B站/YouTube 等平台的二次低码率压缩、强降噪或光流补帧视频（避免为了迁就二压噪点而拉高阈值、毁掉主机素材精度）。

---

## 2. 已确认的核心设计决策

1. **第 1 秒冷启动不爬坡（按事实归一化）**：
   - 废除“预填充 1 秒全 `0.0`”导致的 0→60 假爬坡。
   - 前 1 秒窗口尚未填满时，按**已观测到的真实帧数 / 真实时间跨度**归一化计算 FPS；满 1 秒后按完整滑动窗口计算。
2. **Frametime 对齐主机评测习惯（Digital Foundry 风格）**：
   - 每当新唯一帧到达时，按**与上一唯一帧的真实时间间隔**记录 frametime（如稳 60fps 为 16.7ms，掉 1 帧拉出 33.3ms 尖峰），重复帧期间保持上一已完成帧间隔。
   - 修复原版 `_calculate_current_frametime` 两个实锤 bug：
     - 窗口内不足 2 个唯一帧时返回 `0.0`（彻底消除第 1 帧飙出 `~1000 ms` 并污染 EMA 初始值的问题）。
     - 使用独立的真实跨度计数器而非受 1 秒窗口截断的倒序扫描，避免长卡顿超过 1 秒时数值反而倒减。
3. **重复帧判定：抗压缩噪点 + 局部运动敏感**：
   - 保留双阈值抗噪框架，针对主机内录 / OBS 常规高质量录制调优 `pixel_threshold` 与 `duplicate_threshold`，并评估 `2x2` 采样与**粗网格局部块热点检测**（防止慢镜头、暗场、固定机位下小范围角色/UI 运动被 99% 静止背景稀释，同时过滤 I 帧刷新导致的零散量化噪点）。
   - 提供简明场景档位预设（如 `无损` / `主机内录 & OBS 高质量（默认）` / `自定义`），并在 Seek / 状态栏展示 `diff_ratio` 便于核查。
4. **轻度 VFR 兼容（针对主机内录隐蔽坑）**：
   - 从 `PyAVReader` → `SequentialFrameSource` 传递真实帧时间戳（`pts * time_base`），在 CFR 下与固定帧步长等价，遇到 Xbox/PS5 内录偶发编码丢帧（轻度 VFR）或 `59.94 fps` 时自动按真实时间窗口与帧间隔计算。
5. **屏幕撕裂检测暂缓（P2）**：
   - 现代主机游戏普遍启用 V-Sync / VRR，且有损编码下 v1 的 `row_diff == 0.0` 判定容易失效；本轮暂不接入，专注把 FPS 与 Frametime 做到准确。

---

## 3. 分阶段实施与验证计划

### Phase 0：真实样本剖析（待 Xbox 内录上传 Google Drive 后）
- 通过已连接的 Google Drive 拉取真实 Xbox 内录样本，统计并分析：
  - 容器帧率特征（是否 59.94 fps、是否存在轻度 VFR PTS 跳变）；
  - 真实重复帧 vs 真实新帧（含慢运镜、暗部、I 帧刷新瞬间）的像素差直方图与块级差异分布；
  - 用真实样本确定最优的默认 `pixel_threshold`、整帧 `duplicate_threshold` 与局部块阈值。

### Phase 1：P0 数学层修复（FPS 归一化 + Frametime + PTS）
- **改动文件**：
  - `src/trdrop/video/reader.py`、`src/trdrop/source/sequential.py`、`src/trdrop/types/frames.py`：传递真实帧 PTS（秒或 `Fraction`），保留向后兼容。
  - `src/trdrop/compositor/simple.py`：
    - 修复 `_VideoState` 冷启动按实际已观测窗口归一化，稳态使用真实时间/窗口归一化（解决 59.94 fps 偏高与自定义 `window_size` 问题）；
    - 修复 `_calculate_current_frametime` 首帧假峰值与超 1 秒截断 bug；
    - 统一画面叠加 FPS 与 Seek 状态栏口径。
- **验证**：新增合成视频真值测试（60 / 59.94 / 30-in-60 / 24-in-60 / 23.976 / 短片冷启动 / 长卡顿 / 轻度 VFR），核对现有测试套件兼容性。

### Phase 2：P1 重复帧检测升级与 UI/预设适配
- **改动文件**：
  - `src/trdrop/analysis/strategies.py`、`src/trdrop/analysis/duplicate.py`：实现 Numba 加速的「整帧占比 + 局部块热点」策略及参数配置。
  - `src/trdrop/config/types.py`、`trdrop_preset.example.yaml`：接入 `pixel_threshold`、检测档位预设与有效 `window_size` 配置。
  - `src/trdrop/gui/main_window.py`：增加简洁档位切换，在 Seek 信息中展示 `diff_ratio`。
- **验证**：
  - 合成贴近主机内录 / OBS CQP 18–23 的压缩测试集（含 I 帧刷新、慢运镜、暗场、局部运动）进行量化准确率对比；
  - 使用真实 Xbox 内录样本做人工逐帧抽检与曲线对比。

### Phase 3：P2 按需评估（暂缓）
- 视后续实际需求再评估是否引入抗压缩噪点的撕裂检测。
