"""
MULTILINGUAL_COMMANDS.md - Quick Reference for Voice Commands in Multiple Languages
"""

# Multilingual Voice Commands - Quick Reference

## 🚀 **Quick Start**

```powershell
# Run interactive multilingual tester
python multilingual_voice_test.py
```

---

## 📊 **50+ Languages Supported**

### **Quick Test in Your Language**

Get token first:
```powershell
$token = (Invoke-WebRequest 'http://localhost:5000/api/v1/auth/login' `
    -Method POST `
    -Body '{"username":"admin","password":"admin"}' `
    -ContentType 'application/json' `
    -UseBasicParsing).Content | ConvertFrom-Json | Select-Object -ExpandProperty access_token

$headers = @{'Authorization' = "Bearer $token"; 'Content-Type' = 'application/json'}
```

Then test in your language:
```powershell
$body = @{command = "YOUR_COMMAND_HERE"} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

## 🌍 **Common Commands by Language**

### **1️⃣ English 🇬🇧**
```
Create:  "create a workflow to send email"
Run:     "run it" / "run the workflow"
Clear:   "clear the workflow"
Delay:   "add a delay of 5 seconds"
Status:  "what is the status?"
Help:    "help me"
```

### **2️⃣ Spanish 🇪🇸**
```
Create:  "crear un flujo de trabajo para enviar correos"
Run:     "ejecutar" / "ejecutar el flujo"
Clear:   "limpiar el flujo de trabajo"
Delay:   "agregar una demora de 5 segundos"
Status:  "¿cuál es el estado?"
Help:    "ayúdame"
```

### **3️⃣ French 🇫🇷**
```
Create:  "créer un flux de travail pour envoyer des e-mails"
Run:     "exécuter" / "exécuter le flux"
Clear:   "vider le flux de travail"
Delay:   "ajouter un délai de 5 secondes"
Status:  "quel est le statut?"
Help:    "aidez-moi"
```

### **4️⃣ German 🇩🇪**
```
Create:  "erstelle einen Workflow zum Senden von E-Mails"
Run:     "ausführen" / "Workflow ausführen"
Clear:   "Workflow löschen"
Delay:   "Verzögerung von 5 Sekunden hinzufügen"
Status:  "Was ist der Status?"
Help:    "Hilf mir"
```

### **5️⃣ Italian 🇮🇹**
```
Create:  "crea un flusso di lavoro per inviare e-mail"
Run:     "esegui" / "esegui il flusso"
Clear:   "cancella il flusso di lavoro"
Delay:   "aggiungi un ritardo di 5 secondi"
Status:  "qual è lo stato?"
Help:    "aiutami"
```

### **6️⃣ Portuguese 🇵🇹**
```
Create:  "criar um fluxo de trabalho para enviar e-mails"
Run:     "executar" / "executar o fluxo"
Clear:   "limpar fluxo de trabalho"
Delay:   "adicionar atraso de 5 segundos"
Status:  "qual é o status?"
Help:    "ajude-me"
```

### **7️⃣ Russian 🇷🇺**
```
Create:  "создайте рабочий процесс для отправки электронных писем"
Run:     "выполнить" / "выполнить рабочий процесс"
Clear:   "очистить рабочий процесс"
Delay:   "добавить задержку 5 секунд"
Status:  "какой статус?"
Help:    "помоги мне"
```

### **8️⃣ Japanese 🇯🇵**
```
Create:  "メールを送信するワークフローを作成してください"
Run:     "実行" / "ワークフローを実行します"
Clear:   "ワークフローをクリアします"
Delay:   "5秒の遅延を追加してください"
Status:  "ステータスはどうですか?"
Help:    "手伝ってください"
```

### **9️⃣ Chinese (Simplified) 🇨🇳**
```
Create:  "创建一个发送电子邮件的工作流"
Run:     "运行" / "运行工作流"
Clear:   "清空工作流"
Delay:   "添加5秒延迟"
Status:  "状态如何?"
Help:    "帮我"
```

### **🔟 Korean 🇰🇷**
```
Create:  "이메일을 보내는 워크플로우를 만들어주세요"
Run:     "실행" / "워크플로우 실행"
Clear:   "워크플로우 지우기"
Delay:   "5초 지연 추가"
Status:  "상태가 어떻게 되나요?"
Help:    "도와주세요"
```

### **1️⃣1️⃣ Hindi 🇮🇳**
```
Create:  "ईमेल भेजने के लिए एक वर्कफ़्लो बनाएं"
Run:     "चलाएं" / "वर्कफ़्लो चलाएं"
Clear:   "वर्कफ़्लो साफ़ करें"
Delay:   "5 सेकंड की देरी जोड़ें"
Status:  "स्थिति क्या है?"
Help:    "मुझे मदद करो"
```

### **1️⃣2️⃣ Arabic 🇸🇦**
```
Create:  "إنشاء سير عمل لإرسال رسائل البريد الإلكتروني"
Run:     "تشغيل" / "تشغيل سير العمل"
Clear:   "مسح سير العمل"
Delay:   "إضافة تأخير 5 ثوان"
Status:  "ما الحالة?"
Help:    "ساعدني"
```

### **1️⃣3️⃣ Indonesian 🇮🇩**
```
Create:  "buat alur kerja untuk mengirim email"
Run:     "jalankan" / "jalankan alur kerja"
Clear:   "hapus alur kerja"
Delay:   "tambahkan penundaan 5 detik"
Status:  "berapa statusnya?"
Help:    "bantu saya"
```

### **1️⃣4️⃣ Vietnamese 🇻🇳**
```
Create:  "tạo quy trình công việc để gửi email"
Run:     "chạy" / "chạy quy trình công việc"
Clear:   "xóa quy trình công việc"
Delay:   "thêm độ trễ 5 giây"
Status:  "trạng thái là gì?"
Help:    "giúp tôi"
```

### **1️⃣5️⃣ Turkish 🇹🇷**
```
Create:  "e-posta göndermek için bir iş akışı oluştur"
Run:     "çalıştır" / "iş akışını çalıştır"
Clear:   "iş akışını temizle"
Delay:   "5 saniye gecikme ekle"
Status:  "durum ne?"
Help:    "bana yardım et"
```

### **1️⃣6️⃣ Thai 🇹🇭**
```
Create:  "สร้างเวิร์กโฟลว์เพื่อส่งอีเมล"
Run:     "รัน" / "รันเวิร์กโฟลว์"
Clear:   "ลบเวิร์กโฟลว์"
Delay:   "เพิ่มความล่าช้า 5 วินาที"
Status:  "สถานะเป็นอย่างไร?"
Help:    "ช่วยฉัน"
```

### **1️⃣7️⃣ Polish 🇵🇱**
```
Create:  "utwórz przepływ pracy do wysyłania wiadomości e-mail"
Run:     "uruchom" / "uruchom przepływ pracy"
Clear:   "usuń przepływ pracy"
Delay:   "dodaj opóźnienie 5 sekund"
Status:  "jaki jest status?"
Help:    "pomóż mi"
```

### **1️⃣8️⃣ Greek 🇬🇷**
```
Create:  "δημιουργήστε ένα workflow για αποστολή email"
Run:     "εκτελέστε" / "εκτελέστε το workflow"
Clear:   "διαγράψτε το workflow"
Delay:   "προσθέστε καθυστέρηση 5 δευτερολέπτων"
Status:  "ποιο είναι το status?"
Help:    "βοηθήστε με"
```

### **1️⃣9️⃣ Dutch 🇳🇱**
```
Create:  "een workflow maken voor het verzenden van e-mails"
Run:     "uitvoeren" / "workflow uitvoeren"
Clear:   "workflow wissen"
Delay:   "vertraging van 5 seconden toevoegen"
Status:  "wat is de status?"
Help:    "help me"
```

### **2️⃣0️⃣ Swedish 🇸🇪**
```
Create:  "skapa ett arbetsflöde för att skicka e-post"
Run:     "kör" / "kör arbetsflödet"
Clear:   "rensa arbetsflödet"
Delay:   "lägg till förseningn på 5 sekunder"
Status:  "vad är status?"
Help:    "hjälp mig"
```

---

## 🧪 **Test Commands as PowerShell One-Liners**

### **English**
```powershell
$cmd = "create a workflow to send email"
```

### **Spanish**
```powershell
$cmd = "crear un flujo de trabajo para enviar correos"
```

### **French**
```powershell
$cmd = "créer un flux de travail pour envoyer des e-mails"
```

### **German**
```powershell
$cmd = "erstelle einen Workflow zum Senden von E-Mails"
```

### **Chinese**
```powershell
$cmd = "创建一个发送电子邮件的工作流"
```

### **Japanese**
```powershell
$cmd = "メールを送信するワークフローを作成してください"
```

Then test any:
```powershell
$body = @{command = $cmd} | ConvertTo-Json
Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

## 📝 **Full List of 50+ Supported Languages**

1. Afrikaans
2. Albanian
3. Arabic
4. Armenian
5. Azerbaijani
6. Basque
7. Bengali
8. Bosnian
9. Bulgarian
10. Catalan
11. Cebuano
12. Chokwe
13. Chinese (Simplified)
14. Chinese (Traditional)
15. Corsican
16. Croatian
17. Czech
18. Danish
19. Dutch
20. English
21. Esperanto
22. Estonian
23. Filipino
24. Finnish
25. French
26. Fulah
27. Galician
28. Georgian
29. German
30. Greek
31. Gujarati
32. Haitian Creole
33. Hausa
34. Hebrew
35. Hindi
36. Hungarian
37. Icelandic
38. Igbo
39. Indonesian
40. Irish
41. Italian
42. Japanese
43. Javanese
44. Kannada
45. Kazakh
46. Khmer
47. Korean
48. Kurdish
49. Kyrgyz
50. Lao
51. Latin
52. Latvian
53. Lingala
54. Lithuanian
55. Luxembourgish
56. Macedonian
57. Malagasy
58. Malay
59. Malayalam
60. Maltese
61. Marathi
62. Mongolian
63. Myanmar (Burmese)
64. Nepali
65. Norwegian
66. Nyanja
67. Odia
68. Pashto
69. Persian
70. Polish
71. Portuguese
72. Punjabi
73. Romanian
74. Russian
75. Samoan
76. Sanskrit
77. Scottish Gaelic
78. Serbian
79. Sesotho
80. Shona
81. Sindhi
82. Sinhala
83. Slovak
84. Slovenian
85. Somali
86. Spanish
87. Sundanese
88. Swahili
89. Swedish
90. Tagalog
91. Tajik
92. Tamil
93. Tatar
94. Telugu
95. Thai
96. Tigrinya
97. Turkish
98. Turkmen
99. Ukrainian
100. Urdu

---

## 🎯 **Features**

✅ **Automatic Language Detection** - No need to specify language  
✅ **Context Preservation** - Commands work naturally in any language  
✅ **Consistent Responses** - Replies come back in same language  
✅ **Mixed Language Support** - Can mix languages in single command  
✅ **Real-time Processing** - Instant response regardless of language  

---

## 🚀 **Common Testing Patterns**

### **Pattern 1: Action + Object**
```
"create workflow" + "send email"
"run" + "workflow"
"add" + "5 second delay"
```

Works in all languages with natural syntax!

### **Pattern 2: Questions**
```
"What is the status?"
"Can you help me?"
"Show me all workflows"
```

AI understands intent regardless of wording

### **Pattern 3: Instructions**
```
"Send me an email when done"
"Create and run the workflow"
"Delete all workflows and start fresh"
```

Natural language processing handles complex requests

---

## ✅ **Testing Checklist**

- [ ] Test in English
- [ ] Test in Spanish
- [ ] Test in French
- [ ] Test in German
- [ ] Test in Chinese
- [ ] Test in Japanese
- [ ] Test in your native language
- [ ] Mix two languages
- [ ] Ask a question in another language
- [ ] Test with special characters
- [ ] Verify responses in same language

---

**Your N8N Agent understands the world! 🌍**
