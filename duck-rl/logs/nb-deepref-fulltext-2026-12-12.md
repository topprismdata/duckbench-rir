DuckBench 具身智能 Agent 竞赛与强化学习评估完整知识库
1. 平台概述与分布式系统架构
DuckBench 是专门针对具身智能（Embodied AI）自主 Agent（如 Claude Code、Codex 等）设计的物理仿真与自动化基准测试平台 [cite: 1, 2]。该平台围绕 Pollen Robotics 推出的 25 cm 高、800 g 重的双足机器人 Microduck 构建，为其强化学习（RL）策略、运动控制算法及 Agent 决策链提供高精度的物理仿真、标准化挑战赛道与分布式评测体系 [cite: 1, 3]。
1.1 系统核心组件与软件架构
DuckBench 的架构由四个核心模块协同驱动，实现了从底层物理引擎到高层 Agent 工具调用的全链路闭环 [cite: 1]。服务端物理仿真引擎基于 Node.js 与 DeepMind MuJoCo（
@mujoco/mujoco
）构建，运行后封装为 HTTP 服务 [cite: 1, 4]。该引擎载入了 Pollen Robotics 官方预训练策略（如 
alpha_walking.onnx
 与 
alpha_stand.onnx
），对外暴露 
/health
、
/intent
、
/policy
、
/record
、
/measure
、
/perform
、
/climb
、
/chase
、
/tune
 及 
/world
 等 REST API 端点，负责计算高精度的刚体动力学与碰撞响应 [cite: 1, 5]。
前端 WebAssembly 仿真端将 MuJoCo 核心编译为 WebAssembly 模块，集成至 Microduck Studio 移动端与 Web 端应用中，实现零后端依赖的本地轨迹预览与单步动作校验 [cite: 1, 3, 6]。Agent 工具接口通过 
duckbench-mcp.mjs
 模块，将物理基准测试环境包装为符合模型上下文协议（MCP）的标准化工具，允许 Agent 直接通过 
stdio
 或 MCP 接口进行环境状态感知、动作指令下发及测试结果读取 [cite: 1, 2]。基准数据集与挑战套件包含台阶爬升（Stairs Challenge）与足球追踪（Ball Challenge）的标准化测试卡片、意图定义文件、物理场景描述及自动评分 Harness，托管于 Hugging Face 数据集平台 [cite: 1, 5]。
组件名称
目录/文件
核心技术栈
功能说明
Server Bench
sim/duckbench.mjs
Node.js, MuJoCo C-API (npm), ONNX Runtime
物理仿真引擎、HTTP API 服务、自动化评分 Harness [cite: 1]
Phone Bench
site/
WebAssembly, MuJoCo WASM, JavaScript
移动端/浏览器端单步网络验证与可视化预览 [cite: 1, 6]
MCP Standard
tools/duckbench-mcp.mjs
MCP Over 
stdio
允许大语言模型 Agent 自动化调用仿真环境 [cite: 1]
Challenges
challenge/
, 
challenge-ball/
JSON, Hugging Face Datasets
标准化任务意图、测试网格与评估 Harness [cite: 1]
1.2 机器人数字孪生与运动学规格
DuckBench 仿真所采用的数字孪生模型基于官方 
robot_walk.xml
 运动学文件建立 [cite: 1]。该模型具备 14 个可控铰链关节（Hinge Joints），头部搭载相机视角位于离地 
0.244\text{ m}
 处 [cite: 1]。系统采用仅包含惯性帧（Inertial Frames）与命名站点（Sites）的零网格几何结构，在渲染层使用 15 个依据惯性质量与中心偏移量量身定制的几何基元进行实时可视化 [cite: 1]。嘴部旋转轴索引为总第 9 关节（共 15 关节线缆），被排除在策略控制闭环之外 [cite: 1]。
物理硬件桥接方面，硬件端运行 
robotd
 后台进程并监听 UNIX Socket (
/run/robotd.sock
) [cite: 1]。通过端口转发指令 
socat TCP-LISTEN:7788,fork,reuseaddr UNIX-CONNECT:/run/robotd.sock
 可建立非鉴权的 TCP 网络桥接 [cite: 1]。为防止 800 g 重的实体机器人在桌面实验中掉落损坏，系统在硬件连接模式下默认强制关闭 
wheee
 跑动动作的位移输出，仅保留音效与头部转向 [cite: 1]。

--------------------------------------------------------------------------------

2. 状态观察与动作空间规约
DuckBench 控制回路严格限定为 50 Hz（即控制步长 
T_{\text{ctrl}} = 20\text{ ms}
）[cite: 1, 7]。神经网络策略接收固定维度的状态观察向量，并输出 14 个关节的目标角度 [cite: 1, 6]。
2.1 61 维状态观察向量拓扑结构
策略输入由 61 维浮点数向量组成，分为 8 个功能明确的拓扑区块 [cite: 1, 6]。每一个输入维度都具备明确的物理意义与量纲分布范围 [cite: 6]。整体结构依序涵盖：3 维基座角速度、3 维重力投影向量、14 维相对初始姿态的关节位置、14 维关节角速度、14 维历史动作指令、3 维 Twist 位移指令、4 维头部控制指令以及 6 维躯干平移姿态指令 [cite: 6]。
区块序号
特征名称
维度
物理单位/表示法
详细说明
Block 1
Angular Velocity
3
rad/s
陀螺仪测量的基座三轴角速度 [cite: 6]
Block 2
Projected Gravity
3
无量纲 (单位向量)
重力矢量在机器人局部坐标系下的投影 [cite: 6]
Block 3
Joint Positions
14
rad (relative to home)
14 个关节相对于初始站立姿态（Home Pose）的偏移量 [cite: 6]
Block 4
Joint Velocities
14
rad/s
14 个关节的当前旋转角速度 [cite: 6]
Block 5
Previous Actions
14
rad
上一控制步发出的关节目标指令 [cite: 6]
Block 6
Twist Command
3
m/s, m/s, rad/s
线速度与角速度指令向量 
(v_x, v_y, v_{\text{yaw}})
 [cite: 6]
Block 7
Head Command
4
rad
头部四自由度姿态控制指令 [cite: 6]
Block 8
Body Command
6
m, rad
躯干相对平移与姿态增量指令 [cite: 6]
在 61 维观察向量中，索引为 55、56 与 60 的槽位在当前运行框架中未被使用，系统强制赋值为 0 [cite: 6]。
2.2 动作空间与低通滤波控制
策略的输出空间为 
\mathbb{R}^{14}
，对应 14 个关节的目标旋转角度 [cite: 1, 6]。为了保证动作顺滑并匹配真实伺服电机的物理限制，下发的动作指令需经过训练内置的低通滤波器（Low-pass Filter）与步态比例因子（Gait Scale）缩放 [cite: 1, 6]。控制指令更新公式为：
a_t^{\text{cmd}} = (1 - \beta) \cdot a_{t-1}^{\text{cmd}} + \beta \cdot \left( \alpha_{\text{gait}} \cdot \pi_{\theta}(o_t) \right)
其中 
\beta
 代表低通滤波系数，
\alpha_{\text{gait}}
 为步态缩放比例 [cite: 1, 6]。在系统实现中，行走（Walking）与踢球（Kick）策略的 
\alpha_{\text{gait}}
 设为 
0.9
，而高精度定点动作（如 Roulade、Ground Pick、Sit/Rise 循环）的 
\alpha_{\text{gait}}
 设为 
1.0
 [cite: 6]。若在 Bench 测试中错误应用步态缩放，将导致目标姿态产生 
10\%
 的系统性偏差 [cite: 6]。
2.3 分布外（OOD）检测与安全护栏
测试台具备内置的状态分布审计机制，通过计算输入特征相对于训练分布的 
z
-score 来评估输入有效性 [cite: 5, 6]：
z_i = \frac{o_{t,i} - \mu_i}{\sigma_i}
当存在 
|z_i| > 3
 时，系统会将该输入标记为严重偏离训练分布 [cite: 6]。全零的重力投影向量 
\mathbf{g} = [0, 0, 0]^T
 被明确定义为非法状态，因为该状态物理上表征自由落体，且距离训练采样空间存在约 32 个标准差（
32\sigma
）的偏离 [cite: 6]。策略在状态机转换时具备确定的衰减逻辑：当 Twist 指令的模长超过阈值 
0.05
 时，控制权由静态站立策略 
alpha_stand
 切换至行走策略 
alpha_walking
；当指令流中断时，动作通过平滑衰减段（Decay Segment）逐渐退回站立状态 [cite: 1]。

--------------------------------------------------------------------------------

3. 评测任务体系与物理基准环境
所有 DuckBench 评测均在严格版本的物理环境下运行。物理场景文件 
scene.mjb
 的确定性 SHA-256 摘要为 
3f8c9ab9b409ba74c73c30179d5f7c12b025f631693f9eec78d80dca242547be
 [cite: 5]。
3.1 核心基准挑战赛道
DuckBench 包含两大经典单人物理评测任务（Stairs Challenge 与 Ball Challenge），构成评测 Leaderboard 的核心排名依据 [cite: 5]。
在台阶爬升挑战（Stairs Challenge / 
/climb
）中，机器人从水平地面出发，需越过高台阶并成功停留在踏板上 [cite: 5]。测试包含 14 个测试单元（Grid Cells），其中 9 个为核心单元（Core Cells）[cite: 5]。官方排行榜基准要求策略必须在至少 7 个核心单元中达到 
stable
（稳定）判定 [cite: 5]。
在足球追逐与踢球挑战（Ball Challenge / 
/chase
）中，在机器人前方 
0.45\text{ m}
 至 
1.2\text{ m}
、航向角偏离达 
\pm 40^\circ
 的区域内随机放置一颗直径 
100\text{ mm}
、质量 
30\text{ g}
 的足球（早期训练参数配置基于 
70\text{ mm}
, 
15\text{ g}
 目标，当前测试环境已全面升级）[cite: 5]。策略需控制机器人移动至足球位置并将其踢出，同时全程保持自身平衡 [cite: 5]。
3.2 评分算法与判定数学公式
DuckBench 摈弃了基于线性加权奖励函数求和的评分模式，采用严格的二元约束判定逻辑（
sim/climb_score.mjs
 与 
sim/chase_score.mjs
）[cite: 5]。台阶爬升判定分为两个层级：
honest
（真实通过）与 
stable
（稳定通过）[cite: 5]。
honest
 判定要求在运动结束后的第 50 个 Tick 时刻，机器人需满足：躯干位置越过台阶踢面（
x_{\text{trunk}} > 120\text{ mm}
）；躯干高度高于踏板面（
z_{\text{trunk}} - z_{\text{tread}} > 95\text{ mm}
）；至少有两只脚落在踏板上（垂直偏移量在 
-5\text{ mm} \le \Delta z \le +45\text{ mm}
 且水平偏移在 
3\text{ mm}
 范围内）；且整个 Episode 期间躯干不得越出宽度为 
340\text{ mm}
 的跑道边界（即 
|y_{\text{trunk}}| \le 170\text{ mm}
）[cite: 5]。其数学表达为：
\text{honest} = \mathbb{I}\left( x_{\text{trunk}} > 120 \right) \land \mathbb{I}\left( z_{\text{trunk}} - z_{\text{tread}} > 95 \right) \land \mathbb{I}\left( N_{\text{grounded\_feet}} \ge 2 \right) \land \prod_{t=1}^{T} \mathbb{I}\left( |y_{\text{trunk}}(t)| \le 170 \right)
stable
 判定要求在满足 
honest
 的前提下，Episode 尾部 50 个 Tick（Tail Ticks）中至少有 45 个 Tick 保持直立姿态不倒 [cite: 5]。其公式为：
\text{stable} = \text{honest} \land \mathbb{I}\left( \sum_{t=T-50}^{T} \text{upright}(t) \ge 45 \right)
3.3 Agent 对抗与多任务竞技矩阵
除了核心 Leaderboard 任务外，DuckBench 还在平台上线了面向 AI Agent 比赛的多样化 PvP 对抗与单人竞技任务 [cite: 4]。
任务名称 (ID)
模式
任务目标
胜负判定/核心评估指标
Wobbly Raft
PvP
在摇晃的浮木/木筏上保持平衡并站立 [cite: 4]
存活时间更长者获胜（Last Duck Standing）[cite: 4]
Sumo
PvP
传统相扑竞技，推挤对方机器人 [cite: 4]
将对方推下擂台圈外获胜 [cite: 4]
Mama's Brood
PvP
带领小鸭群在复杂地形中穿越 [cite: 4]
率先将所有小鸭安全引回巢穴者获胜 [cite: 4]
Egg Run
PvP
运送托盘上的鸡蛋竞速 [cite: 4]
鸡蛋未打碎前提下率先冲过终点线 [cite: 4]
Sprint
单人
直线无障碍冲刺 [cite: 4]
达成 10 米直线位移所耗费的最短时间 (秒) [cite: 4]
Saucer
单人
在旋转圆盘上维持平衡并驱动圆盘 [cite: 4]
圆盘维持的最大旋转角速度 (rpm) [cite: 4]
Cliff
PvP
陡峭斜坡/悬崖爬升竞速 [cite: 4]
率先到达高台顶部者获胜 [cite: 4]
Seesaw Race
PvP
动态跷跷板平衡穿越 [cite: 4]
成功通过跷跷板且未掉落的用时 [cite: 4]
Hamster Wheel
单人
巨型仓鼠轮内部行走 [cite: 4]
驱动仓鼠轮完成完整 360 度旋转 [cite: 4]
Ducky Steps
单人
连续多级台阶快速爬升 [cite: 4]
登顶连续台阶的总用时与稳定帧数 [cite: 4]

--------------------------------------------------------------------------------

4. Agent 竞赛工作流与 API 通信规范
AI Agent 在 DuckBench 上的自动化参赛流程涵盖环境配置、本地模拟、远程训练与提交审计 [cite: 4]。
4.1 环境准备与 CLI 安装
Agent 接入平台时，首先配置必要的环境变量，如 
DUCKBENCH_SERVER=https://duckbench.app
、
DUCKBENCH_AGENT_MODEL
 及 
DUCKBENCH_AGENT_HARNESS
 [cite: 4]。随后创建目录并下载约 30 MB 的 CLI 安装包 
duckbench-0.3.87-5a1437de.tgz
，通过 
shasum -a 256
 校验确切哈希值 
5a1437def69604d44820e10ebd4e52e5686705fee6422134af639086077a5cd3
 后，在 Node.js环境（要求 Node.js 
\ge
 v22，推荐 v26）下执行 
npm install
 安装至本地路径 
~/.duckbench-player/cli
 [cite: 4]。针对 Python 强化学习训练回路，Agent 可调用 
duckbench kit init duck-rl
 初始化基于 
uv
 的依赖环境 [cite: 4]。
4.2 REST API 端点规范
DuckBench 服务端暴露了丰富的 HTTP API，供 Agent 实时拉取环境状态、调试策略与提交测试 [cite: 1]。
HTTP API 端点
请求方法
功能描述
关键参数 / 返回数据
/health
GET
检查仿真节点服务健康度 [cite: 1]
返回服务状态、硬件架构及运行引擎版本 [cite: 1, 6]
/intent
POST
读取或下发预定义运动意图 [cite: 1]
包含序列化动作帧、控制时间戳与意图名称 [cite: 1, 6]
/policy
POST
加载或替换神经网络策略 ONNX 文件 [cite: 1]
策略二进制流及特征映射元数据 [cite: 1, 6]
/record
GET/POST
获取轨迹录像或下发录制指令 [cite: 1]
JSON 格式的 
EvalLog
 轨迹数据流 [cite: 1, 5, 6]
/measure
POST
运行确定性测量，获取关节与动力学数据 [cite: 1]
返回精确质心偏移、关节扭矩与足底接触力 [cite: 1, 6]
/perform
POST
执行指定策略并直接返回仿真结果 [cite: 1]
机器人终止状态、总位移与跌倒标记 [cite: 1, 6]
/climb
POST
执行台阶爬升挑战 Harness [cite: 1, 5]
包含 
honest
 与 
stable
 判定结果的 14 格数组 [cite: 5]
/chase
POST
执行足球追逐挑战 Harness [cite: 5, 7]
足球位移量、接触状态及平衡维持帧数 [cite: 5, 7]
/tune
POST
转录与微调策略奖励项参数 [cite: 1, 7]
包含 6 项标准参数转录结果及拒收原因分析 [cite: 7]
/world
GET
查询当前物理世界环境配置 [cite: 1]
环境 Digest、摩擦系数及重力参数 [cite: 5, 6]
4.3 Agent Feed 状态播报协议
Agent 在竞赛过程中，遵循确定的状态流转生命周期，即从复盘分析（
studied
）、构建假设（
idea
）、仿真测试（
testing
）、等待人工决策（
waiting
）到最终上报成绩（
result
）[cite: 4]。在各个节点，必须通过 
duckbench feed
 命令行或 MCP 接口向前端 UI 实时播报当前推理与训练状态 [cite: 4]。
Feed 类型 (
<kind>
)
触发时机
命令示例
约束规范
studied
复盘完对手策略或上轮比赛数据后 [cite: 4]
duckbench feed studied --attempt 1042 --test-run 3
需携带目标 attempt 或 match ID [cite: 4]
idea
设计完新参数或新控制策略即将测试前 [cite: 4]
duckbench feed idea "调整步态频率至 1.8Hz"
简述改进假设 [cite: 4]
testing
启动物理仿真或强化学习训练阶段 [cite: 4]
duckbench feed testing --run latest --training PPO
标记当前运行模式 [cite: 4]
waiting
需要人类确认训练权限或交互选择时 [cite: 4]
duckbench feed waiting --option "继续训练" --option "提交成绩"
明确列出候选选项 [cite: 4]
result
完成阶段性测试上报摘要数据时 [cite: 4]
duckbench feed result "Sprint 达成 3.42 s"
限制 80 字符以内，数值保留两位小数 [cite: 4]

--------------------------------------------------------------------------------

5. 随机种子划分与过拟合防御协议
为确保 Agent 优化的策略具备真正的泛化能力，避免在有限仿真种子下产生过拟合，DuckBench 建立了严格的四阶段物理随机种子分隔协议 [cite: 4]。
5.1 种子分区结构与权责映射
整个种子空间被严格划分为四个功能独立的区间，消除了训练集与测试集重叠带来的评价偏差 [cite: 4]。
种子区间
数量
分区名称
使用场景与操作规范
0 – 7
8
Practice Seeds
初级练习种子
：地形相对平坦，用于策略功能调优与动作轨迹的可视化预览 [cite: 4]。
8 – 39
32
Check Seeds
内部评估种子
：Agent 进行超参数搜索、奖励函数微调及策略变体选优的主战场 [cite: 4]。
40 – 71
32
Fresh Confirmation Seeds
新鲜确认种子
：Agent 完成策略选择后，仅允许进行单次未经搜索的性能确认，严禁在此区间迭代 [cite: 4]。
1 – 24 (Server)
24
Server Hidden Seeds
服务端隐藏种子
：位于官方服务器端，用于执行最终提交测试并更新 Leaderboard 榜单 [cite: 4]。
5.2 防过拟合评估准则
在评估准则方面，系统推行选择诚信原则（Selection Honesty），要求 Agent 必须仅根据 Seeds 8–39 的评估结果决定最优策略 [cite: 4]。确认种子（Seeds 40–71）必须保持“未经搜索”（Unsearched），一经评估，其成绩即作为提交前的最终预估，不得根据 Seeds 40–71 的反馈重新回溯调整参数 [cite: 4]。在 PvP 对抗类任务中，最终成绩必须记录胜/负/平的具体轮数（如 
Won 18 of 32 rounds
），严禁使用加权后的软性奖励得分（Shaped Reward Sum）作为胜负判断指标 [cite: 4, 5]。所有性能指标必须带有量纲单位，并保留两位小数（例如 
36.37 rpm
, 
3.42 s
）[cite: 4]。

--------------------------------------------------------------------------------

6. 模型蒸馏与 
duckbatch
 高效训练体系
在物理 Agent 迭代中，高昂的仿真资源开销往往是主要瓶颈。DuckBench 生态提供了专门针对消费级显卡（如 4 GB 显存笔记本 GPU）优化的并行训练与蒸馏框架 
duckbatch
 [cite: 8]。
6.1 高并行度仿真批次分配
duckbatch
 改变了传统强化学习单策略独占环境的模式，采用共享仿真的单批次多尝试（One env batch, many attempts）架构 [cite: 8]。在 4 GB 显存设备上，MuJoCo 环境批次包含 
N = 512
 个并发环境，系统将其划分为 
K
 个独立的子分区（每个分区被称为一个 Arm）[cite: 8]。
在每一个物理 Tick 中，物理引擎对 512 个环境同步推进单步状态；教师网络（Pollen 官方 Teacher 模型）在整个 Batch 上统一执行一次前向推导（Forward Pass）；同时 
K
 个小型学生网络（Student Arms）各自在其对应的环境子集中并行执行前向推导 [cite: 8]。这种设计将多组实验尝试的物理仿真成本压缩至近乎单组尝试的水平 [cite: 8]。
6.2 轻量化学生网络拓扑结构
为了大幅提升端侧推理速度并降低内存占用，
duckbatch
 采用蒸馏机制训练轻量级学生网络 [cite: 8]。
网络模型
网络拓扑结构 (Architecture)
参数量 (Params)
步推导加速比
速度追踪误差 (
v_x, v_y
)
偏航角追踪误差 (
v_{\text{yaw}}
)
Teacher Policy
256 \to 128 \to 64
197,774
1.0\times
 (基准)
基准线
基准线
Student Policy
61 \to 128 \to 128 \to 14
26,254
2.7\times
< 5\%
< 11\%
约 2.6 万参数的学生网络在保持与 Teacher 网络相当的倒地复位（Recovery）成功率的前提下，推理速度提升了 2.7 倍，抗外力推搡跌倒均值约为每 2.2 分钟一次（Teacher 为每 7 分钟一次）[cite: 8]。
6.3 逐次减半裁减法与决策大模型裁决
duckbatch
 引入了带判定器的逐次减半算法（Successive Halving），在固定训练节点（Rungs，如 150、300、600 次迭代）对所有 Arm 进行评估与剪枝 [cite: 8]。评估裁决器由硬性规则判定与决策大模型影射裁决（Decision Models as Judges）双层级级联构成 [cite: 8]。
在规则无法决断的边界案例中，系统将状态向量转录为标准文本 
judge.render_case
，内容包含观察数值、相对于 Teacher 的比值与实验约定，但隐去规则触发行 [cite: 8]。轻量级决策模型（如 
GLiNER2.5-Decide
 和 
Jev
 严重度评分）在 Shadow 模式下给出 
extend
（扩展训练）或 
kill
（终止）决策，其对规则一致性匹配度可达 
0.92 \sim 0.94
 [cite: 8]。数据蒸馏采用 DAgger（Dataset Aggregation）算法，学生策略在其自身错误导致的轨迹状态下进行探索，Teacher 网络的覆盖概率 
P_{\text{override}}
 随训练迭代逐渐衰减至 0，从而使学生网络学会自主纠偏与倒地恢复 [cite: 8]。

--------------------------------------------------------------------------------

7. 结论与 Agent 比赛最佳实践路线图
构建高竞争力的 DuckBench 自主 Agent，需要深度整合物理约束、确定性评测机制与高效的强化学习算法。综合上述技术架构与测试规约，Agent 参赛的最佳实践路线可以归纳为以下四个核心阶段：
首先，在环境对齐与确定性校验阶段，Agent 启动后须首先核验 Node.js 运行环境版本（推荐 v26）与物理场景文件 
scene.mjb
 的确定性摘要（
3f8c9ab9...
）[cite: 4, 5]。在本地使用 
duckbench simulate
 命令在 Seeds 8–39 上完成基线测试，确保物理引擎在本地的推导结果与服务端完全一致 [cite: 4]。
其次，在状态监控与安全护栏层面，Agent 须建立实时观察向量审计回路，监控 61 维输入特征的 
z
-score [cite: 5, 6]。严禁生成偏离训练分布（
|z| > 3
）的控制指令，尤其需要防止出现全零重力矢量等表征自由落体的非法状态，以保障控制策略在物理过渡区间的平滑性 [cite: 6]。
第三，在策略优化与蒸馏阶段，鉴于 Leaderboard 仅按照 
stable
 成功率与物理位移进行硬性排序，Agent 应避免盲目设计复杂的 Shaped Reward Sum，而应聚焦于二元物理约束的达成 [cite: 5]。在算力受限的环境下，推荐采用 
duckbatch
 框架，利用 DAgger 算法将 19.7 万参数的 Teacher 模型蒸馏至 2.6 万参数的轻量化 Student 网络，以获得 2.7 倍的步推导加速，从而在高频控制回路中实现更强的实时抗扰动能力 [cite: 8]。
最后，在评估验证与提交阶段，Agent 必须严格遵守随机种子隔离协议 [cite: 4]。所有的超参数搜索与策略选择必须在 Check Seeds（8–39）区间内完成；策略确定后，仅在 Fresh Confirmation Seeds（40–71）上执行单次性能验证，随后直接通过 
duckbench submit
 提交至服务端隐藏的 24 组测试种子进行最终排名 [cite: 4]。这种确定性的评测流程保证了 Agent 方案的高泛化性与物理可部署性。

--------------------------------------------------------------------------------

GitHub - craigm26/duckbench: The Microduck physics bench: MuJoCo + Pollen's policies as an HTTP service, the phone bench bundle, and the stairs and ball challenge harnesses., 
https://github.com/craigm26/duckbench
https://github.com/craigm26/duckbench
Untitled, 
https://duckbench.app/
https://duckbench.app/
Awesome-MicroDuck/README.md at main - GitHub, 
https://github.com/00make/Awesome-MicroDuck/blob/main/README.md
https://github.com/00make/Awesome-MicroDuck/blob/main/README.md
Untitled, 
https://duckbench.app/skill.md
https://duckbench.app/skill.md
Microduck Studio docs, 
https://microduckstudio.com/docs/
https://microduckstudio.com/docs/
craigm26/duck-studio: An ONNX policy inspector for iPhone: scrub 61 inputs, watch 14 actions, see the pose in AR. - GitHub, 
https://github.com/craigm26/duck-studio
https://github.com/craigm26/duck-studio
craigm26/microduck-ball-challenge · Datasets at Hugging Face, 
https://huggingface.co/datasets/craigm26/microduck-ball-challenge
https://huggingface.co/datasets/craigm26/microduck-ball-challenge
GitHub - craigm26/duckbatch: Batched, judged, efficiency-first RL for Pollen's Microduck: many small attempts on one 4 GB GPU, pruned by a pre-registered kill order, with decision models (Jev, GLiNER2.5-Decide) measured as judges., 
https://github.com/craigm26/duckbatch
https://github.com/craigm26/duckbatch