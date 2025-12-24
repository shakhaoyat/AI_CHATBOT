# Example API Usage

## Using Python Requests

```python
import requests
import json

API_URL = "http://localhost:8000"

# 1. Upload a document
with open("invoice.pdf", "rb") as f:
    files = {"file": f}
    response = requests.post(f"{API_URL}/upload", files=files)
    result = response.json()
    file_id = result["file_id"]
    print(f"Uploaded: {result}")

# 2. Query the document
query_data = {
    "question": "What are the payment terms?",
    "file_id": file_id,
    "top_k": 5
}
response = requests.post(f"{API_URL}/query", json=query_data)
result = response.json()
print(f"Answer: {result['answer']}")
print(f"Sources: {result['metadata']['sources']}")

# 3. Query with image (OCR)
import base64

with open("image.jpg", "rb") as f:
    image_base64 = base64.b64encode(f.read()).decode()

query_data = {
    "question": "What text is in this image?",
    "image_base64": image_base64,
    "top_k": 3
}
response = requests.post(f"{API_URL}/query", json=query_data)
result = response.json()
print(f"Answer: {result['answer']}")
```

## Using cURL (PowerShell)

### Upload
```powershell
curl -X POST "http://localhost:8000/upload" -F "file=@document.pdf"
```

### Query
```powershell
$body = @{
    question = "What is the total amount?"
    top_k = 5
} | ConvertTo-Json

curl -X POST "http://localhost:8000/query" `
  -H "Content-Type: application/json" `
  -d $body
```

### List Files
```powershell
curl -X GET "http://localhost:8000/files"
```

### Delete File
```powershell
curl -X DELETE "http://localhost:8000/files/abc123"
```

## Using JavaScript/Node.js

```javascript
const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');

const API_URL = 'http://localhost:8000';

// Upload file
async function uploadFile(filePath) {
    const form = new FormData();
    form.append('file', fs.createReadStream(filePath));
    
    const response = await axios.post(`${API_URL}/upload`, form, {
        headers: form.getHeaders()
    });
    
    return response.data;
}

// Query
async function query(question, fileId = null, topK = 5) {
    const response = await axios.post(`${API_URL}/query`, {
        question: question,
        file_id: fileId,
        top_k: topK
    });
    
    return response.data;
}

// Usage
(async () => {
    // Upload
    const uploadResult = await uploadFile('invoice.pdf');
    console.log('Uploaded:', uploadResult);
    
    // Query
    const queryResult = await query(
        'What are the payment terms?',
        uploadResult.file_id
    );
    console.log('Answer:', queryResult.answer);
})();
```

## Common Use Cases

### 1. Invoice Processing
```python
# Upload invoice
response = requests.post(
    f"{API_URL}/upload",
    files={"file": open("invoice.pdf", "rb")},
    data={"metadata": json.dumps({"type": "invoice", "year": "2024"})}
)

# Ask questions
questions = [
    "What is the invoice number?",
    "What is the total amount?",
    "When is payment due?",
    "What are the line items?"
]

for q in questions:
    result = requests.post(
        f"{API_URL}/query",
        json={"question": q, "file_id": file_id}
    ).json()
    print(f"{q}\n→ {result['answer']}\n")
```

### 2. Document Search Across Multiple Files
```python
# Upload multiple documents
file_ids = []
for doc in ["contract1.pdf", "contract2.pdf", "terms.docx"]:
    response = requests.post(
        f"{API_URL}/upload",
        files={"file": open(doc, "rb")}
    )
    file_ids.append(response.json()["file_id"])

# Search across all documents (no file_id specified)
result = requests.post(
    f"{API_URL}/query",
    json={"question": "What is the termination clause?", "top_k": 10}
).json()

print(result['answer'])
```

### 3. Image Analysis with OCR
```python
import base64

# Scan or photo of document
with open("scanned_receipt.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

# Query with image
result = requests.post(
    f"{API_URL}/query",
    json={
        "question": "What is the total amount on this receipt?",
        "image_base64": image_data
    }
).json()

print(f"Total: {result['answer']}")
```

### 4. Database Querying
```python
# Upload SQLite database
response = requests.post(
    f"{API_URL}/upload",
    files={"file": open("sales.db", "rb")}
)

# Ask natural language questions about the data
questions = [
    "What are the top 5 products by revenue?",
    "Show me customers from California",
    "What was the total sales in Q4 2023?"
]

for q in questions:
    result = requests.post(
        f"{API_URL}/query",
        json={"question": q}
    ).json()
    print(f"{q}\n→ {result['answer']}\n")
```
