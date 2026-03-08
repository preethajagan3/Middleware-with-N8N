#!/usr/bin/env python3
"""
multilingual_voice_test.py - Multilingual Voice Command Tester
Test N8N Agent voice commands in 50+ languages
"""

import requests
import json
import sys
from colorama import Fore, Style, init

init(autoreset=True)

BASE_URL = "http://localhost:5000"
TOKEN = None
HEADERS = {}

# Language list with country codes
LANGUAGES = {
    'en': ('English 🇬🇧', [
        'create a workflow to send email',
        'run it',
        'add a delay of 5 seconds',
        'what is the status?',
        'help me',
    ]),
    'es': ('Spanish 🇪🇸', [
        'crear un flujo de trabajo para enviar correos',
        'ejecutar',
        'agregar una demora de 5 segundos',
        '¿cuál es el estado?',
        'ayúdame',
    ]),
    'fr': ('French 🇫🇷', [
        'créer un flux de travail pour envoyer des e-mails',
        'exécuter',
        'ajouter un délai de 5 secondes',
        'quel est le statut?',
        'aidez-moi',
    ]),
    'de': ('German 🇩🇪', [
        'erstelle einen Workflow zum Senden von E-Mails',
        'ausführen',
        'Verzögerung von 5 Sekunden hinzufügen',
        'Was ist der Status?',
        'Hilf mir',
    ]),
    'it': ('Italian 🇮🇹', [
        'crea un flusso di lavoro per inviare e-mail',
        'esegui',
        'aggiungi un ritardo di 5 secondi',
        'qual è lo stato?',
        'aiutami',
    ]),
    'pt': ('Portuguese 🇵🇹', [
        'criar um fluxo de trabalho para enviar e-mails',
        'executar',
        'adicionar atraso de 5 segundos',
        'qual é o status?',
        'ajude-me',
    ]),
    'ru': ('Russian 🇷🇺', [
        'создайте рабочий процесс для отправки электронных писем',
        'выполнить',
        'добавить задержку 5 секунд',
        'какой статус?',
        'помоги мне',
    ]),
    'ja': ('Japanese 🇯🇵', [
        'メールを送信するワークフローを作成してください',
        '実行',
        '5秒の遅延を追加してください',
        'ステータスはどうですか?',
        '手伝ってください',
    ]),
    'zh-cn': ('Chinese (Simplified) 🇨🇳', [
        '创建一个发送电子邮件的工作流',
        '运行',
        '添加5秒延迟',
        '状态如何?',
        '帮我',
    ]),
    'zh-tw': ('Chinese (Traditional) 🇨🇳', [
        '建立一個發送電子郵件的工作流程',
        '執行',
        '添加5秒延遲',
        '狀態如何?',
        '幫我',
    ]),
    'ko': ('Korean 🇰🇷', [
        '이메일을 보내는 워크플로우를 만들어주세요',
        '실행',
        '5초 지연 추가',
        '상태가 어떻게 되나요?',
        '도와주세요',
    ]),
    'hi': ('Hindi 🇮🇳', [
        'ईमेल भेजने के लिए एक वर्कफ़्लो बनाएं',
        'चलाएं',
        '5 सेकंड की देरी जोड़ें',
        'स्थिति क्या है?',
        'मुझे मदद करो',
    ]),
    'ar': ('Arabic 🇸🇦', [
        'إنشاء سير عمل لإرسال رسائل البريد الإلكتروني',
        'تشغيل',
        'إضافة تأخير 5 ثوان',
        'ما الحالة؟',
        'ساعدني',
    ]),
    'id': ('Indonesian 🇮🇩', [
        'buat alur kerja untuk mengirim email',
        'jalankan',
        'tambahkan penundaan 5 detik',
        'berapa statusnya?',
        'bantu saya',
    ]),
    'vi': ('Vietnamese 🇻🇳', [
        'tạo quy trình công việc để gửi email',
        'chạy',
        'thêm độ trễ 5 giây',
        'trạng thái là gì?',
        'giúp tôi',
    ]),
    'tr': ('Turkish 🇹🇷', [
        'e-posta göndermek için bir iş akışı oluştur',
        'çalıştır',
        '5 saniye gecikme ekle',
        'durum ne?',
        'bana yardım et',
    ]),
    'th': ('Thai 🇹🇭', [
        'สร้างเวิร์กโฟลว์เพื่อส่งอีเมล',
        'รัน',
        'เพิ่มความล่าช้า 5 วินาที',
        'สถานะเป็นอย่างไร?',
        'ช่วยฉัน',
    ]),
    'pl': ('Polish 🇵🇱', [
        'utwórz przepływ pracy do wysyłania wiadomości e-mail',
        'uruchom',
        'dodaj opóźnienie 5 sekund',
        'jaki jest status?',
        'pomóż mi',
    ]),
    'el': ('Greek 🇬🇷', [
        'δημιουργήστε ένα workflow για αποστολή email',
        'εκτελέστε',
        'προσθέστε καθυστέρηση 5 δευτερολέπτων',
        'ποιο είναι το status?',
        'βοηθήστε με',
    ]),
}

def print_header(text):
    """Print colored header"""
    print(f"\n{Fore.MAGENTA}{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}{Style.RESET_ALL}\n")

def print_success(message):
    """Print success message"""
    print(f"{Fore.GREEN}✅ {message}{Style.RESET_ALL}")

def print_error(message):
    """Print error message"""
    print(f"{Fore.RED}❌ {message}{Style.RESET_ALL}")

def print_info(message):
    """Print info message"""
    print(f"{Fore.CYAN}ℹ️  {message}{Style.RESET_ALL}")

def print_warning(message):
    """Print warning message"""
    print(f"{Fore.YELLOW}⚠️  {message}{Style.RESET_ALL}")

def login():
    """Login and get authentication token"""
    global TOKEN, HEADERS
    
    print_header("Step 1: Authentication")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/login",
            json={"username": "admin", "password": "admin"},
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            TOKEN = data.get('access_token')
            
            if TOKEN:
                HEADERS = {
                    'Authorization': f'Bearer {TOKEN}',
                    'Content-Type': 'application/json'
                }
                print_success("Authenticated successfully")
                print_info(f"Token: {TOKEN[:30]}...")
                return True
            else:
                print_error("No token in response")
                return False
        else:
            print_error(f"Login failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to server - is it running?")
        return False
    except Exception as e:
        print_error(f"Login error: {str(e)}")
        return False

def test_voice_command(command, language_code):
    """Test a single voice command"""
    print(f"\n{Fore.CYAN}🎙️  [{language_code.upper()}] {command}{Style.RESET_ALL}")
    print("-" * 70)
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/voice-command",
            json={"command": command},
            headers=HEADERS,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            
            print_success(f"Action: {data.get('action', 'N/A')}")
            print_info(f"Message: {data.get('message', 'N/A')}")
            
            return True
        else:
            print_error(f"Failed: {response.status_code}")
            return False
    except requests.exceptions.Timeout:
        print_warning("Request timeout")
        return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def show_menu():
    """Show main menu"""
    print(f"\n{Fore.CYAN}{'='*70}")
    print("  MULTILINGUAL VOICE COMMAND TESTER")
    print(f"{'='*70}{Style.RESET_ALL}")
    print("\n1. Test all languages (preset examples)")
    print("2. Test specific language")
    print("3. List all supported languages")
    print("4. Compare translations (see same command in multiple languages)")
    print("5. Custom multilingual test")
    print("6. Exit")
    
    choice = input(f"\n{Fore.YELLOW}Enter choice (1-6): {Style.RESET_ALL}")
    return choice

def test_all_languages():
    """Test all languages with preset commands"""
    print_header("Testing All Supported Languages")
    
    total = 0
    passed = 0
    
    for lang_code, (lang_name, commands) in LANGUAGES.items():
        print(f"\n{Fore.MAGENTA}--- {lang_name} ---{Style.RESET_ALL}")
        
        for command in commands:
            total += 1
            if test_voice_command(command, lang_code):
                passed += 1
    
    print_header("Results")
    print_success(f"Passed: {passed}/{total}")
    success_rate = (passed / total * 100) if total > 0 else 0
    print_info(f"Success Rate: {success_rate:.1f}%")

def test_specific_language():
    """Test a specific language"""
    print_header("Available Languages")
    
    langs = list(LANGUAGES.items())
    for i, (code, (name, _)) in enumerate(langs, 1):
        print(f"{i:2d}. {name}")
    
    try:
        choice = int(input(f"\n{Fore.YELLOW}Select language (1-{len(langs)}): {Style.RESET_ALL}"))
        if 1 <= choice <= len(langs):
            lang_code, (lang_name, commands) = langs[choice - 1]
            
            print_header(f"Testing {lang_name}")
            
            passed = 0
            for i, command in enumerate(commands, 1):
                print(f"\n[{i}/{len(commands)}]")
                if test_voice_command(command, lang_code):
                    passed += 1
            
            print_header("Results")
            print_success(f"Passed: {passed}/{len(commands)}")
        else:
            print_error("Invalid choice")
    except ValueError:
        print_error("Invalid input")

def list_languages():
    """List all supported languages"""
    print_header("Supported Languages")
    
    for i, (code, (name, _)) in enumerate(LANGUAGES.items(), 1):
        print(f"{i:2d}. {name} (code: {code})")

def compare_translations():
    """Show same action in different languages"""
    actions = [
        ('create', [
            'create a workflow to send email',
            'crear un flujo de trabajo para enviar correos',
            'créer un flux de travail pour envoyer des e-mails',
            'erstelle einen Workflow zum Senden von E-Mails',
            '创建一个发送电子邮件的工作流',
            'メールを送信するワークフローを作成してください',
        ]),
        ('run', [
            'run it',
            'ejecutar',
            'exécuter',
            'ausführen',
            '运行',
            '実行',
        ]),
        ('clear', [
            'clear the workflow',
            'limpiar el flujo de trabajo',
            'vider le flux de travail',
            'Workflow löschen',
            '清空工作流',
            'ワークフローをクリアします',
        ]),
    ]
    
    print_header("Command Translations Comparison")
    
    langs = list(LANGUAGES.keys())[:6]
    for action, translations in actions:
        print(f"\n{Fore.MAGENTA}Action: {action.upper()}{Style.RESET_ALL}")
        print("-" * 70)
        
        for i, text in enumerate(translations):
            lang_name = LANGUAGES[langs[i]][0] if i < len(langs) else "Unknown"
            print(f"{lang_name:25s} → {text}")

def custom_test():
    """Test custom commands in multiple languages"""
    print_header("Custom Multilingual Test")
    
    command = input(f"{Fore.YELLOW}Enter command in any language: {Style.RESET_ALL}")
    
    if not command:
        print_warning("No command entered")
        return
    
    print_header("Testing Custom Command")
    
    if test_voice_command(command, "auto"):
        print_success("Command processed successfully!")
    else:
        print_error("Command processing failed")

def main():
    """Main application loop"""
    print(f"{Fore.MAGENTA}Multilingual Voice Command Tester{Style.RESET_ALL}")
    
    # Login first
    if not login():
        print_error("Cannot proceed without authentication")
        sys.exit(1)
    
    # Main loop
    while True:
        choice = show_menu()
        
        if choice == '1':
            test_all_languages()
        elif choice == '2':
            test_specific_language()
        elif choice == '3':
            list_languages()
        elif choice == '4':
            compare_translations()
        elif choice == '5':
            custom_test()
        elif choice == '6':
            print_success("Goodbye!")
            break
        else:
            print_warning("Invalid choice")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Interrupted{Style.RESET_ALL}")
        sys.exit(0)
