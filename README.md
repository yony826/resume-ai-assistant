# AI简历优化助手

一个基于AI的简历优化工具，支持上传PDF或Word格式的简历文件，使用AI模型进行智能分析和优化。

## 功能特点

- 支持PDF和Word格式的简历上传
- 智能解析简历内容
- AI驱动的简历质量分析
- 根据职位描述优化简历
- 输出优化后的Word和PDF格式文档
- 支持多种AI模型（Qwen、DeepSeek、豆包）

## 技术栈

- Python
- Streamlit（Web应用框架）
- OpenAI兼容接口（统一调用多模型）
- PyPDF2（PDF解析）
- python-docx（Word文档处理）
- reportlab（PDF生成）

## 安装步骤

### 1. 克隆项目

```bash
cd "D:\AI learning\AI-practice\简历项目"
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置API密钥

复制 `.env.example` 文件为 `.env`，并填入你的API密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置至少一个AI服务的API密钥：

```env
# 通义千问
QWEN_API_KEY=your_api_key

# DeepSeek
DEEPSEEK_API_KEY=your_api_key

# 豆包
DOUBAO_API_KEY=your_api_key
```

### 4. 运行应用

```bash
streamlit run main.py
```

浏览器会自动打开 http://localhost:8501

## 使用方法

1. 在侧边栏选择AI模型
2. 上传你的简历文件（PDF或Word格式）
3. （可选）输入职位描述信息
4. 点击"分析简历"按钮进行简历分析
5. 点击"优化简历"按钮进行简历优化
6. 查看优化结果并下载优化后的简历

## 项目结构

```
.
├── main.py                    # Streamlit应用入口
├── config.py                  # 配置文件
├── requirements.txt           # 依赖包列表
├── core/                      # 核心业务逻辑
│   ├── ai_client.py           # AI API客户端
│   ├── resume_parser.py       # 简历解析器
│   ├── resume_optimizer.py    # 简历优化器
│   └── document_generator.py  # 文档生成器
├── models/                    # 数据模型
│   ├── resume.py              # 简历模型
│   └── job_description.py     # 职位描述模型
├── utils/                     # 工具函数
├── templates/                 # 提示词模板
├── outputs/                   # 输出目录
└── .env.example              # 环境变量示例
```

## API密钥获取

### 通义千问 (Qwen)
- 访问 https://dashscope.console.aliyun.com/
- 注册账号并创建API Key

### DeepSeek
- 访问 https://platform.deepseek.com/
- 注册账号并创建API Key

### 豆包 (Doubao)
- 访问 https://console.volcengine.com/ark
- 注册账号并创建API Key

## 注意事项

1. 请妥善保管你的API密钥，不要将 `.env` 文件提交到版本控制系统
2. 确保上传的简历文件不超过10MB
3. AI优化结果仅供参考，请根据实际情况进行调整
4. 确保简历内容真实，不要编造不存在的信息

## 许可证

MIT License
