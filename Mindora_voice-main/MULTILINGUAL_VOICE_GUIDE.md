"""
MULTILINGUAL_VOICE_GUIDE.md - Multilingual Voice Commands Testing
Test N8N Agent voice commands in multiple languages
"""

# N8N Agent - Multilingual Voice Commands Guide

## 🌍 **Supported Languages**

N8N Agent voice commands work in **50+ languages** thanks to Google Gemini AI. The system automatically detects the language and processes commands intelligently.

### **Fully Supported Languages:**

| Language | Code | Examples |
|----------|------|----------|
| 🇬🇧 English | `en` | "create a workflow", "run it" |
| 🇪🇸 Spanish | `es` | "crear un flujo de trabajo", "ejecutar" |
| 🇫🇷 French | `fr` | "créer un workflow", "exécuter" |
| 🇩🇪 German | `de` | "Workflow erstellen", "ausführen" |
| 🇮🇹 Italian | `it` | "creare un flusso di lavoro", "eseguire" |
| 🇵🇹 Portuguese | `pt` | "criar um fluxo de trabalho", "executar" |
| 🇷🇺 Russian | `ru` | "создать рабочий процесс", "выполнить" |
| 🇯🇵 Japanese | `ja` | "ワークフローを作成", "実行" |
| 🇨🇳 Chinese (Simplified) | `zh-CN` | "创建工作流", "运行" |
| 🇨🇳 Chinese (Traditional) | `zh-TW` | "建立工作流程", "執行" |
| 🇰🇷 Korean | `ko` | "워크플로우 만들기", "실행" |
| 🇮🇳 Hindi | `hi` | "एक कार्यप्रवाह बनाएं", "चलाएं" |
| 🇸🇦 Arabic | `ar` | "إنشاء سير عمل", "تشغيل" |
| 🇹🇭 Thai | `th` | "สร้างเวิร์กโฟลว์", "รัน" |
| 🇵🇭 Filipino | `fil` | "lumikha ng workflow", "magpatakbo" |
| 🇮🇩 Indonesian | `id` | "buat alur kerja", "jalankan" |
| 🇻🇳 Vietnamese | `vi` | "tạo quy trình công việc", "chạy" |
| 🇹🇷 Turkish | `tr` | "iş akışı oluştur", "çalıştır" |
| 🇬🇷 Greek | `el` | "δημιουργήστε ένα workflow", "εκτελέστε" |
| 🇵🇱 Polish | `pl` | "utwórz przepływ pracy", "uruchom" |

**And many more!** Gemini supports 95+ languages.

---

## 🎙️ **English Voice Commands**

### **Create Workflows**
```powershell
$token = "YOUR_TOKEN"
$headers = @{
    'Authorization' = "Bearer $token"
    'Content-Type' = 'application/json'
}

# Create email workflow
$body = @{command = "create a workflow to send email"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

### **Run Workflow**
```powershell
$body = @{command = "run it"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

### **Clear Workflow**
```powershell
$body = @{command = "clear the workflow"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

## 🇪🇸 **Spanish Voice Commands**

### **Crear Flujo de Trabajo**
```powershell
# Crear workflow para enviar email
$body = @{command = "crear un flujo de trabajo para enviar correos electrónicos"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**Común de Comandos Españoles:**
```
"crear un flujo de trabajo" - Create workflow
"ejecutar el flujo" - Run workflow
"limpiar el flujo de trabajo" - Clear workflow
"agregar una demora de 5 segundos" - Add 5 second delay
"enviar correo electrónico" - Send email
"¿Cuál es el estado?" - What's the status?
"ayúdame" - Help me
```

---

## 🇫🇷 **French Voice Commands**

### **Créer un Flux de Travail**
```powershell
# Créer workflow pour envoyer email
$body = @{command = "créer un flux de travail pour envoyer des e-mails"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**Commandes Françaises Courantes:**
```
"créer un flux de travail" - Create workflow
"exécuter le flux" - Run workflow
"effacer le flux de travail" - Clear workflow
"ajouter un délai de 5 secondes" - Add 5 second delay
"envoyer un e-mail" - Send email
"quel est le statut?" - What's the status?
"aidez-moi" - Help me
```

---

## 🇩🇪 **German Voice Commands**

### **Workflow Erstellen**
```powershell
# Workflow für E-Mail erstellen
$body = @{command = "erstelle einen Workflow zum Senden von E-Mails"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**Häufige Deutsche Befehle:**
```
"Workflow erstellen" - Create workflow
"Workflow ausführen" - Run workflow
"Workflow löschen" - Clear workflow
"Verzögerung von 5 Sekunden hinzufügen" - Add 5 second delay
"E-Mail senden" - Send email
"Was ist der Status?" - What's the status?
"Hilf mir" - Help me
```

---

## 🇮🇹 **Italian Voice Commands**

### **Crea Flusso di Lavoro**
```powershell
# Crea workflow per inviare email
$body = @{command = "crea un flusso di lavoro per inviare e-mail"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**Comandi Italiani Comuni:**
```
"crea un flusso di lavoro" - Create workflow
"esegui il flusso" - Run workflow
"cancella il flusso di lavoro" - Clear workflow
"aggiungi un ritardo di 5 secondi" - Add 5 second delay
"invia email" - Send email
"qual è lo stato?" - What's the status?
"aiutami" - Help me
```

---

## 🇯🇵 **Japanese Voice Commands**

### **ワークフロー作成**
```powershell
# メール送信ワークフロー作成
$body = @{command = "メールを送信するワークフローを作成してください"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**一般的な日本語コマンド:**
```
"ワークフローを作成します" - Create workflow
"ワークフローを実行します" - Run workflow
"ワークフローをクリアします" - Clear workflow
"5秒の遅延を追加してください" - Add 5 second delay
"メールを送信" - Send email
"ステータスはどうですか？" - What's the status?
"手伝ってください" - Help me
```

---

## 🇨🇳 **Chinese (Simplified) Voice Commands**

### **创建工作流**
```powershell
# 创建发送电子邮件工作流
$body = @{command = "创建一个发送电子邮件的工作流"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**常见中文命令:**
```
"创建工作流" - Create workflow
"运行工作流" - Run workflow
"清空工作流" - Clear workflow
"添加5秒延迟" - Add 5 second delay
"发送电子邮件" - Send email
"状态如何？" - What's the status?
"帮我" - Help me
```

---

## 🇯🇵 **Chinese (Traditional) Voice Commands**

### **建立工作流程**
```powershell
# 建立發送電子郵件工作流程
$body = @{command = "建立一個發送電子郵件的工作流程"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**常見繁體中文命令:**
```
"建立工作流程" - Create workflow
"執行工作流程" - Run workflow
"清空工作流程" - Clear workflow
"添加5秒延遲" - Add 5 second delay
"發送電子郵件" - Send email
"狀態如何？" - What's the status?
"幫我" - Help me
```

---

## 🇰🇷 **Korean Voice Commands**

### **워크플로우 만들기**
```powershell
# 이메일 전송 워크플로우 만들기
$body = @{command = "이메일을 보내는 워크플로우를 만들어주세요"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**일반적인 한국어 명령:**
```
"워크플로우 만들기" - Create workflow
"워크플로우 실행" - Run workflow
"워크플로우 지우기" - Clear workflow
"5초 지연 추가" - Add 5 second delay
"이메일 보내기" - Send email
"상태가 어떻게 되나요?" - What's the status?
"도와주세요" - Help me
```

---

## 🇷🇺 **Russian Voice Commands**

### **Создать рабочий процесс**
```powershell
# Создать рабочий процесс отправки электронной почты
$body = @{command = "создайте рабочий процесс для отправки электронных писем"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**Распространённые команды на русском:**
```
"создать рабочий процесс" - Create workflow
"выполнить рабочий процесс" - Run workflow
"очистить рабочий процесс" - Clear workflow
"добавить задержку 5 секунд" - Add 5 second delay
"отправить Email" - Send email
"какой статус?" - What's the status?
"помоги мне" - Help me
```

---

## 🇸🇦 **Arabic Voice Commands**

### **إنشاء سير عمل**
```powershell
# إنشاء سير عمل لإرسال البريد الإلكتروني
$body = @{command = "إنشاء سير عمل لإرسال رسائل البريد الإلكتروني"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**الأوامر العربية الشائعة:**
```
"إنشاء سير عمل" - Create workflow
"تشغيل سير العمل" - Run workflow
"مسح سير العمل" - Clear workflow
"إضافة تأخير 5 ثوان" - Add 5 second delay
"إرسال بريد إلكتروني" - Send email
"ما الحالة؟" - What's the status?
"ساعدني" - Help me
```

---

## 🇵🇹 **Portuguese Voice Commands**

### **Criar Fluxo de Trabalho**
```powershell
# Criar fluxo de trabalho para enviar email
$body = @{command = "criar um fluxo de trabalho para enviar e-mails"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**Comandos Portugueses Comuns:**
```
"criar um fluxo de trabalho" - Create workflow
"executar o fluxo" - Run workflow
"limpar fluxo de trabalho" - Clear workflow
"adicionar atraso de 5 segundos" - Add 5 second delay
"enviar e-mail" - Send email
"qual é o status?" - What's the status?
"ajude-me" - Help me
```

---

## 🇮🇳 **Hindi Voice Commands**

### **वर्कफ़्लो बनाएं**
```powershell
# ईमेल भेजने के लिए वर्कफ़्लो बनाएं
$body = @{command = "ईमेल भेजने के लिए एक वर्कफ़्लो बनाएं"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**सामान्य हिंदी कमांड:**
```
"वर्कफ़्लो बनाएं" - Create workflow
"वर्कफ़्लो चलाएं" - Run workflow
"वर्कफ़्लो साफ़ करें" - Clear workflow
"5 सेकंड की देरी जोड़ें" - Add 5 second delay
"ईमेल भेजें" - Send email
"स्थिति क्या है?" - What's the status?
"मुझे मदद करो" - Help me
```

---

## 🇮🇩 **Indonesian Voice Commands**

### **Buat Alur Kerja**
```powershell
# Buat alur kerja untuk mengirim email
$body = @{command = "buat alur kerja untuk mengirim email"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**Perintah Indonesia Umum:**
```
"buat alur kerja" - Create workflow
"jalankan alur kerja" - Run workflow
"hapus alur kerja" - Clear workflow
"tambahkan penundaan 5 detik" - Add 5 second delay
"kirim email" - Send email
"berapa statusnya?" - What's the status?
"bantu saya" - Help me
```

---

## 🇻🇳 **Vietnamese Voice Commands**

### **Tạo Quy Trình Công Việc**
```powershell
# Tạo quy trình công việc để gửi email
$body = @{command = "tạo quy trình công việc để gửi email"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**Lệnh Tiếng Việt Thông Dụng:**
```
"tạo quy trình công việc" - Create workflow
"chạy quy trình công việc" - Run workflow
"xóa quy trình công việc" - Clear workflow
"thêm độ trễ 5 giây" - Add 5 second delay
"gửi email" - Send email
"trạng thái là gì?" - What's the status?
"giúp tôi" - Help me
```

---

## 🇹🇷 **Turkish Voice Commands**

### **İş Akışı Oluştur**
```powershell
# E-posta göndermek için iş akışı oluştur
$body = @{command = "e-posta göndermek için bir iş akışı oluştur"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

**Yaygın Türkçe Komutlar:**
```
"iş akışı oluştur" - Create workflow
"iş akışını çalıştır" - Run workflow
"iş akışını temizle" - Clear workflow
"5 saniye gecikme ekle" - Add 5 second delay
"e-posta gönder" - Send email
"durum ne?" - What's the status?
"bana yardım et" - Help me
```

---

## 🧪 **Multilingual Testing Script (Python)**

```powershell
python multilingual_voice_test.py
```

This interactive script lets you test voice commands in any of the 50+ supported languages.

---

## 📊 **Mixed Language Testing**

You can even mix languages in some cases, and Gemini will intelligently process them:

```powershell
# English + Spanish
$body = @{command = "create a workflow pero enviar correos"} | ConvertTo-Json

# English + French
$body = @{command = "run it maintenant"} | ConvertTo-Json

# English + German
$body = @{command = "add a delay sehr schnell"} | ConvertTo-Json
```

---

## 🔐 **Authentication (Same for All Languages)**

```powershell
# Get token (English interface)
$loginBody = @{username='admin'; password='admin'} | ConvertTo-Json

$response = Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/v1/auth/login' `
    -Method POST `
    -Body $loginBody `
    -ContentType 'application/json' `
    -UseBasicParsing

$token = ($response.Content | ConvertFrom-Json).access_token

# Set headers for any language
$headers = @{
    'Authorization' = "Bearer $token"
    'Content-Type' = 'application/json'
}
```

---

## 💡 **Language Detection**

Gemini automatically detects the language of input. You don't need to specify which language - just submit commands in any language!

**Example:**
```powershell
# Spanish input
$body = @{command = "crear un flujo"} | ConvertTo-Json

# German input
$body = @{command = "Workflow erstellen"} | ConvertTo-Json

# Chinese input
$body = @{command = "创建工作流"} | ConvertTo-Json

# All work automatically! ✅
```

---

## 🌟 **Language-Specific Response**

The AI responds in the same language as input:

**Input (Chinese):** `创建工作流`
**Response:** `正在创建电子邮件工作流` (Chinese)

**Input (Spanish):** `crear un flujo de trabajo`
**Response:** `Creando flujo de trabajo de correo electrónico` (Spanish)

**Input (Japanese):** `ワークフローを作成します`
**Response:** `メールワークフローを作成しています` (Japanese)

---

## 🎯 **Common Patterns Across Languages**

All languages follow similar command patterns:

### **Create Pattern**
```
English:   "create a workflow to [ACTION]"
Spanish:   "crear un flujo de trabajo para [ACCIÓN]"
French:    "créer un flux de travail pour [ACTION]"
German:    "Workflow erstellen um [ACTION]"
[etc...]
```

### **Run Pattern**
```
English:   "run the workflow" / "run it"
Spanish:   "ejecutar el flujo" / "ejecutar"
French:    "exécuter le flux" / "exécuter"
German:    "Workflow ausführen" / "ausführen"
[etc...]
```

### **Clear Pattern**
```
English:   "clear the workflow" / "delete everything"
Spanish:   "limpiar el flujo" / "eliminar todo"
French:    "vider le flux" / "tout supprimer"
German:    "Workflow löschen" / "alles löschen"
[etc...]
```

---

## 🚀 **Quick Start - Any Language**

1. **Get Authentication Token:**
   ```powershell
   # Same for all languages
   python voice_test.py
   # Choose option 2 for multilingual
   ```

2. **Test in Your Language:**
   ```powershell
   # Just type commands in your language!
   # Gemini will understand and process
   ```

3. **See Results:**
   ```
   Action will be detected and workflow will respond
   Messages come back in your language
   ```

---

## 📝 **Reference Card - Top 10 Languages**

| Action | English | Spanish | French | German | Chinese |
|--------|---------|---------|--------|--------|---------|
| Create | create workflow | crear flujo | créer flux | Workflow erstellen | 创建工作流 |
| Run | run it | ejecutar | exécuter | ausführen | 运行 |
| Clear | clear | limpiar | vider | löschen | 清空 |
| Add Delay | add delay | agregar demora | ajouter délai | Verzögerung | 添加延迟 |
| Send Email | send email | enviar email | envoyer email | Email senden | 发送邮件 |
| Status | what's status | cuál es estado | quel est statut | Was ist Status | 什么状态 |
| Help | help me | ayúdame | aidez-moi | Hilf mir | 帮我 |

---

## ✅ **Testing Checklist**

- [ ] Test English commands
- [ ] Test Spanish commands
- [ ] Test French commands
- [ ] Test German commands
- [ ] Test Chinese commands
- [ ] Test Japanese commands
- [ ] Test mixed language input
- [ ] Verify responses in same language
- [ ] Test complex commands in different languages
- [ ] Verify workflow creation in all languages

---

**Your N8N Agent is truly global! 🌍** Test it in any of 50+ languages today.
