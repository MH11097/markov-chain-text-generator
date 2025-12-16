# Markov Chain Text Generator - Tiếng Việt

Demo sinh văn bản tự động tiếng Việt sử dụng Markov Chain. Dự án này được tạo ra cho mục đích giáo dục, giúp hiểu rõ cách hoạt động của Markov Chain trong NLP.

## Features

- 🔗 **Markov Chain Text Generation**: Sinh văn bản tiếng Việt tự động
- 📊 **Multi-order Support**: Hỗ trợ order 1-4, so sánh kết quả
- 🔄 **Compare Mode**: So sánh output giữa các orders khác nhau
- **Transition Graph**: Visualization graph chuyển đổi giữa các từ
- 🇻🇳 **Vietnamese Tokenization**: Sử dụng underthesea để tokenize tiếng Việt chính xác

## Demo

![Demo Screenshot](docs/screenshot.png)

## Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Clone repo
git clone <repo-url>
cd markov-chain

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# hoặc: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### Run

```bash
python app.py
```

Mở browser tại http://localhost:5000

## Project Structure

```
markov-chain/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── markov_generator.py   # Core Markov Chain logic
│   ├── vietnamese_tokenizer.py # Vietnamese word segmentation
│   ├── graph_builder.py      # D3.js graph data builder
│   └── routes.py             # API endpoints
├── static/
│   ├── js/
│   │   ├── main.js           # Frontend logic
│   │   └── graph.js          # D3.js visualization
│   └── css/
│       └── style.css
├── templates/
│   └── index.html
├── data/
│   └── samples/              # Vietnamese text samples
├── tests/
├── docs/
│   └── how-markov-works.md   # Tutorial
├── app.py                    # Entry point
└── requirements.txt
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Main page |
| GET | `/api/samples` | List available samples |
| POST | `/api/generate` | Generate text (single order) |
| POST | `/api/compare` | Generate text (multiple orders) |
| GET | `/api/graph` | Get transition graph data |

### Example: Generate Text

```bash
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"sample": "truyen_ngan", "order": 2, "length": 50}'
```

## How Markov Chain Works

Xem chi tiết tại [docs/how-markov-works.md](docs/how-markov-works.md)

**TL;DR**: Markov Chain dự đoán từ tiếp theo dựa trên N từ trước đó (N = order).

```
Order 1: P(từ_tiếp | từ_hiện_tại)
Order 2: P(từ_tiếp | từ_hiện_tại, từ_trước)
Order 3: P(từ_tiếp | 3 từ gần nhất)
```

- **Order thấp (1)**: Ngẫu nhiên hơn, ít logic
- **Order cao (3-4)**: Chặt chẽ hơn, gần giống văn bản gốc

## Tech Stack

- **Backend**: Flask, markovify
- **Vietnamese NLP**: underthesea
- **Frontend**: Tailwind CSS, D3.js
- **No database** - stateless, models cached in memory

## Development

```bash
# Run tests
pytest

# Run with debug mode
FLASK_DEBUG=1 python app.py
```

## Limitations

- Chất lượng output phụ thuộc vào lượng data training
- Order cao với ít data có thể reproduce văn bản gốc
- Không hiểu ngữ nghĩa, chỉ học pattern thống kê

## License

MIT License - Sử dụng tự do cho mục đích học tập và giáo dục.

## Contributing

Pull requests are welcome! Đặc biệt cần:
- Thêm sample data tiếng Việt
- Cải thiện UI/UX
- Thêm unit tests
