# Markov Chain cho Text Generation

Hướng dẫn chi tiết về cách Markov Chain hoạt động trong việc sinh văn bản tự động.

## Markov Chain là gì?

**Markov Chain** (Chuỗi Markov) là một mô hình xác suất mô tả chuỗi các sự kiện, trong đó xác suất của mỗi sự kiện chỉ phụ thuộc vào trạng thái trước đó.

### Tính chất Markov (Markov Property)

> Tương lai chỉ phụ thuộc vào hiện tại, không phụ thuộc vào quá khứ xa hơn.

```
P(X_n+1 | X_n, X_n-1, ..., X_1) = P(X_n+1 | X_n)
```

## Áp dụng cho Text Generation

### Ý tưởng cơ bản

1. **Training**: Đọc văn bản, đếm tần suất từ nào xuất hiện sau từ nào
2. **Generation**: Chọn từ tiếp theo dựa trên xác suất đã học

### Ví dụ đơn giản

Văn bản training:
```
"Tôi đi học. Tôi đi chơi. Tôi về nhà."
```

Ma trận chuyển đổi (Order 1):
```
Tôi → đi (66%), về (33%)
đi  → học (50%), chơi (50%)
về  → nhà (100%)
```

Khi generate từ "Tôi":
- 66% chọn "đi"
- 33% chọn "về"

## Order (Bậc) của Markov Chain

**Order** xác định số từ trước đó được xem xét.

### Order 1 (Unigram)
```
P(từ_tiếp | từ_hiện_tại)
```

Chỉ nhìn 1 từ trước. Kết quả thường ngẫu nhiên, ít logic.

**Ví dụ**: Từ "đi" có thể dẫn đến "học", "chơi", "làm", "ăn"...

### Order 2 (Bigram)
```
P(từ_tiếp | từ_hiện_tại, từ_trước)
```

Nhìn 2 từ trước. Văn bản coherent hơn.

**Ví dụ**: "Tôi đi" → "học" có xác suất khác với "Anh đi" → "học"

### Order 3, 4... (Higher-order)

Nhìn nhiều từ hơn. Văn bản chặt chẽ hơn nhưng:
- Cần nhiều data training hơn
- Dễ reproduce văn bản gốc

## So sánh các Orders

| Order | Pros | Cons |
|-------|------|------|
| 1 | Sáng tạo, đa dạng | Vô nghĩa, ngẫu nhiên |
| 2 | Cân bằng tốt | Cần data vừa phải |
| 3 | Coherent, logic | Cần nhiều data |
| 4 | Rất chặt chẽ | Dễ copy văn bản gốc |

## Xử lý tiếng Việt

### Vấn đề: Word Segmentation

Tiếng Việt có từ ghép:
- "học sinh" = 1 từ (student)
- "học" + "sinh" = 2 từ khác nghĩa

### Giải pháp: underthesea

```python
from underthesea import word_tokenize

text = "Tôi là học sinh"
tokens = word_tokenize(text)
# ['Tôi', 'là', 'học_sinh']
```

Từ ghép được nối bằng `_` để giữ nguyên nghĩa.

## Implementation

### 1. Tokenization
```python
# Chuyển văn bản thành tokens
"Tôi là học sinh" → ["Tôi", "là", "học_sinh"]
```

### 2. Build Transition Matrix
```python
# Đếm tần suất chuyển đổi
transitions = {
    ("Tôi",): {"là": 5, "đi": 3},
    ("là",): {"học_sinh": 2, "giáo_viên": 1},
    ...
}
```

### 3. Generate
```python
def generate(start_word, max_words):
    current = start_word
    result = [current]

    for _ in range(max_words):
        next_word = random_choice(transitions[current])
        result.append(next_word)
        current = next_word

    return " ".join(result)
```

## Limitations

### 1. Không hiểu ngữ nghĩa
Markov Chain chỉ học pattern thống kê, không hiểu nghĩa.

### 2. Không có long-term memory
Chỉ nhớ N từ gần nhất (N = order).

### 3. Sparse Data Problem
Order cao + ít data = nhiều state không có transition.

### 4. No creativity
Chỉ reproduce patterns từ training data.

## So sánh với Deep Learning

| Aspect | Markov Chain | Neural Networks |
|--------|-------------|-----------------|
| Training data | Ít (~KB) | Nhiều (~GB) |
| Training time | Nhanh (giây) | Chậm (giờ/ngày) |
| Quality | Trung bình | Tốt |
| Interpretable | Có | Khó |
| Memory | Thấp | Cao |

## Khi nào dùng Markov Chain?

✅ **Nên dùng**:
- Demo/Education
- Prototype nhanh
- Data ít
- Không cần chất lượng cao
- Text generation đơn giản

❌ **Không nên dùng**:
- Production chatbot
- Cần coherent dài
- Cần hiểu ngữ nghĩa
- Yêu cầu chất lượng cao

## Tài liệu tham khảo

1. [Markov Chains - Wikipedia](https://en.wikipedia.org/wiki/Markov_chain)
2. [markovify - Python library](https://github.com/jsvine/markovify)
3. [underthesea - Vietnamese NLP](https://github.com/undertheseanlp/underthesea)
