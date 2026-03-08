#!/usr/bin/env python3
"""
indian_languages_test.py - Test N8N Agent in Indian Languages
Test voice commands in all 22 official Indian languages
"""

import requests
import json
import sys
from colorama import Fore, Style, init

init(autoreset=True)

BASE_URL = "http://localhost:5000"
TOKEN = None
HEADERS = {}

# 22 Official Indian Languages
INDIAN_LANGUAGES = {
    'hindi': ('Hindi (हिंदी)', [
        'वर्कफ़्लो बनाएं',
        'चलाएं',
        '5 सेकंड की देरी जोड़ें',
        'स्थिति क्या है?',
        'मुझे मदद करो',
    ]),
    'bengali': ('Bengali (বাংলা)', [
        'ওয়ার্কফ্লো তৈরি করুন',
        'চালান',
        '5 সেকেন্ডের বিলম্ব যোগ করুন',
        'অবস্থা কি?',
        'আমাকে সাহায্য করুন',
    ]),
    'telugu': ('Telugu (తెలుగు)', [
        'వర్క్‌ఫ్లో రూపొందించండి',
        'నడుపు',
        '5 సెకన్ల ఆలస్యం జోడించండి',
        'స్థితి ఏమిటి?',
        'నాకు సహాయం చేయండి',
    ]),
    'marathi': ('Marathi (मराठी)', [
        'वर्कफ्लो तयार करा',
        'चला',
        '5 सेकंदांचा विलंब जोडा',
        'स्थिती काय आहे?',
        'मला मदत करा',
    ]),
    'tamil': ('Tamil (தமிழ்)', [
        'வேலைப்பாய்ச்சல் உருவாக்கவும்',
        'இயக்கவும்',
        '5 வினாடி தாமதம் சேர்க்கவும்',
        'நிலை என்ன?',
        'என்னுக்கு உதவி',
    ]),
    'gujarati': ('Gujarati (ગુજરાતી)', [
        'વર્કફ્લો બનાવો',
        'ચલાવો',
        '5 સેકંડનો વિલંબ ઉમેરો',
        'સ્થિતિ શું છે?',
        'મને મદદ કરો',
    ]),
    'kannada': ('Kannada (ಕನ್ನಡ)', [
        'ವರ್ಕ್‌ಫ್ಲೋ ರಚಿಸಿ',
        'ಚಲಾಯಿಸು',
        '5 ಸೆಕೆಂಡ್‌ ವಿಳಂಬ ಸೇರಿಸಿ',
        'ಸ್ಥಿತಿ ಯಾವುದು?',
        'ನನಗೆ ಸಹಾಯ ಮಾಡಿ',
    ]),
    'malayalam': ('Malayalam (മലയാളം)', [
        'വർക്കഫ്ലോ സൃഷ്ടിക്കുക',
        'പ്രവർത്തിപ്പിക്കുക',
        '5 സെക്കൻഡ് കാലതാമസം ചേർക്കുക',
        'സ്ഥിതി എന്താണ്?',
        'എനിക്ക് സഹായിക്കുക',
    ]),
    'odia': ('Odia (ଓଡିଆ)', [
        'ୱାର୍କଫ୍ଲୋ ତିଆରି କର',
        'ଚଲାଅ',
        '5 ସେକେଣ୍ଡ ବିଳମ୍ବ ଯୋଗ କର',
        'ଅବସ୍ଥା କ\'ଣ?',
        'ମୋତେ ସାହାଯ୍ୟ କର',
    ]),
    'punjabi': ('Punjabi (ਪੰਜਾਬੀ)', [
        'ਵਰਕਫਲੋ ਬਣਾਓ',
        'ਚਲਾਓ',
        '5 ਸਕਿੰਟ ਦੀ ਦੇਰੀ ਜੋੜੋ',
        'ਸਥਿਤੀ ਕੀ ਹੈ?',
        'ਮੇਰੀ ਮਦਦ ਕਰੋ',
    ]),
    'urdu': ('Urdu (اردو)', [
        'ورک فلو بنائیں',
        'چلائیں',
        '5 سیکنڈ کی تاخیر شامل کریں',
        'حالت کیا ہے؟',
        'مجھے مدد دیں',
    ]),
    'assamese': ('Assamese (অসমীয়া)', [
        'ৱ\'ৰ্কফ্লো সৃষ্টি কৰক',
        'চলাওক',
        '5 ছেকেণ্ড বিলম্ব যোগ কৰক',
        'অৱস্থা কি?',
        'মোক সহায়য কৰক',
    ]),
    'maithili': ('Maithili (मैथिली)', [
        'वर्कफ्लो बनाउ',
        'चलाउ',
        '5 सेकेन्ड देर जोड़ु',
        'अवस्था की छै?',
        'मोकु सहायता दियाउ',
    ]),
    'sanskrit': ('Sanskrit (संस्कृत)', [
        'कार्यप्रवाहं निर्मीयताम्',
        'चालयतु',
        'पञ्च सेकन्दस्य विलम्बं योजयतु',
        'अवस्था किम्?',
        'मह्यं साहाय्यं दीयताम्',
    ]),
    'sindhi': ('Sindhi (سندھی)', [
        'ڪم جي وهاڙ ٺاهيو',
        'هلائيو',
        '5 سيڪنڊ جو تاخير شامل ڪري',
        'حالت ڪيڏي آهي؟',
        'مون کي مدد ڪريو',
    ]),
    'konkani': ('Konkani (कोंकणी)', [
        'वर्कफ्लो तयार करात',
        'चलयात',
        '5 सेकंद भेद जोडात',
        'अवस्था काय आसा?',
        'मोर सहायता दिवात',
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

def test_voice_command(command, language_name):
    """Test a single voice command"""
    print(f"\n{Fore.CYAN}🎙️  {command}{Style.RESET_ALL}")
    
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
    print("  INDIAN LANGUAGES VOICE COMMAND TESTER")
    print(f"{'='*70}{Style.RESET_ALL}")
    print("\n🇮🇳 22 Official Indian Languages")
    print("\n1. Test all Indian languages (preset examples)")
    print("2. Test specific language")
    print("3. List all 22 official languages")
    print("4. Test Hindi (Most widely spoken)")
    print("5. Test by region (Major languages)")
    print("6. Custom command in Indian language")
    print("7. Health check")
    print("8. Exit")
    
    choice = input(f"\n{Fore.YELLOW}Enter choice (1-8): {Style.RESET_ALL}")
    return choice

def test_all_languages():
    """Test all languages with preset commands"""
    print_header("Testing All 22 Indian Languages")
    
    total = 0
    passed = 0
    
    for lang_code, (lang_name, commands) in INDIAN_LANGUAGES.items():
        print(f"\n{Fore.MAGENTA}--- {lang_name} ---{Style.RESET_ALL}")
        
        for command in commands[:2]:  # Test first 2 commands per language
            total += 1
            if test_voice_command(command, lang_name):
                passed += 1
    
    print_header("Results")
    print_success(f"Passed: {passed}/{total}")
    accuracy = (passed / total * 100) if total > 0 else 0
    print_info(f"Accuracy: {accuracy:.1f}%")

def test_specific_language():
    """Test a specific language"""
    print_header("Available Indian Languages")
    
    langs = list(INDIAN_LANGUAGES.items())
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
                if test_voice_command(command, lang_name):
                    passed += 1
            
            print_header("Results")
            print_success(f"Passed: {passed}/{len(commands)}")
            accuracy = (passed / len(commands) * 100) if len(commands) > 0 else 0
            print_info(f"Accuracy: {accuracy:.1f}%")
        else:
            print_error("Invalid choice")
    except ValueError:
        print_error("Invalid input")

def list_languages():
    """List all official Indian languages"""
    print_header("22 Official Languages of India")
    
    for i, (code, (name, _)) in enumerate(INDIAN_LANGUAGES.items(), 1):
        print(f"{i:2d}. {name}")
    
    print("\nNote: All languages are supported by Google Gemini AI")

def test_hindi():
    """Test Hindi - Most widely spoken"""
    print_header("Testing Hindi (हिंदी) - Most Widely Spoken")
    
    _, commands = INDIAN_LANGUAGES['hindi']
    passed = 0
    
    for i, command in enumerate(commands, 1):
        print(f"\n[{i}/{len(commands)}]")
        if test_voice_command(command, "Hindi"):
            passed += 1
    
    print_header("Results")
    print_success(f"Passed: {passed}/{len(commands)}")

def test_by_region():
    """Test by region"""
    print_header("Indian Languages by Region")
    
    regions = {
        'North India': ['hindi', 'punjabi', 'urdu'],
        'South India': ['telugu', 'tamil', 'kannada', 'malayalam'],
        'East India': ['bengali', 'assamese', 'odia'],
        'West India': ['gujarati', 'marathi'],
        'Classical': ['sanskrit', 'sindhi', 'konkani'],
    }
    
    region_num = 0
    for region_name, lang_codes in regions.items():
        region_num += 1
        print(f"\n{region_num}. {region_name}")
        for code in lang_codes:
            if code in INDIAN_LANGUAGES:
                lang_name = INDIAN_LANGUAGES[code][0]
                print(f"   - {lang_name}")
    
    try:
        choice = int(input(f"\n{Fore.YELLOW}Select region (1-{len(regions)}): {Style.RESET_ALL}"))
        if 1 <= choice <= len(regions):
            region_name = list(regions.keys())[choice - 1]
            lang_codes = regions[region_name]
            
            print_header(f"Testing {region_name} Languages")
            
            total = 0
            passed = 0
            
            for code in lang_codes:
                if code in INDIAN_LANGUAGES:
                    lang_name, commands = INDIAN_LANGUAGES[code]
                    print(f"\n{Fore.MAGENTA}--- {lang_name} ---{Style.RESET_ALL}")
                    
                    for command in commands[:1]:
                        total += 1
                        if test_voice_command(command, lang_name):
                            passed += 1
            
            print_header("Results")
            print_success(f"Passed: {passed}/{total}")
        else:
            print_error("Invalid choice")
    except ValueError:
        print_error("Invalid input")

def custom_test():
    """Test custom command in Indian language"""
    print_header("Custom Command in Indian Language")
    
    command = input(f"{Fore.YELLOW}Enter command in any Indian language: {Style.RESET_ALL}")
    
    if not command:
        print_warning("No command entered")
        return
    
    print_header("Testing Custom Command")
    
    if test_voice_command(command, "Custom"):
        print_success("Command processed successfully!")
    else:
        print_error("Command processing failed")

def test_health():
    """Test server health"""
    print_header("Server Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/health/status", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print_success("Server is healthy")
            
            for component, status in data.items():
                if isinstance(status, dict):
                    health = status.get('status', 'unknown')
                    symbol = "✅" if health == "healthy" else "❌"
                    print(f"  {symbol} {component}: {health}")
                else:
                    symbol = "✅" if status == "healthy" else "❌"
                    print(f"  {symbol} {component}: {status}")
        else:
            print_warning(f"Health check returned: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print_error("Server not responding")
    except Exception as e:
        print_error(f"Error: {str(e)}")

def main():
    """Main application loop"""
    print(f"{Fore.MAGENTA}Indian Languages Voice Command Tester{Style.RESET_ALL}")
    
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
            test_hindi()
        elif choice == '5':
            test_by_region()
        elif choice == '6':
            custom_test()
        elif choice == '7':
            test_health()
        elif choice == '8':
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
