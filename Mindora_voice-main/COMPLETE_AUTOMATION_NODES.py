#!/usr/bin/env python3
"""
COMPLETE_AUTOMATION_NODES.py - Full N8N-style automation node implementations
Copy functions from here to add to napp.py
"""

import os
import json
import smtplib
import requests
import sqlite3
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ============================================================================
# TRIGGER NODES (How workflows start)
# ============================================================================

def execute_email_trigger(run_id, node, input_data, context):
    """
    Trigger workflow when new email arrives
    
    Usage:
    {
        "type": "email_trigger",
        "config": {
            "email": "your@gmail.com",
            "password": "app_password",
            "folder": "INBOX",
            "unread_only": true,
            "check_interval_minutes": 5
        }
    }
    """
    cfg = node.get("config", {}) or {}
    email = cfg.get("email")
    folder = cfg.get("folder", "INBOX")
    unread_only = cfg.get("unread_only", True)
    
    try:
        import imaplib
        
        password = cfg.get("password")
        if not (email and password):
            return {"error": "Missing email credentials", "triggered": False}
        
        # Connect to Gmail
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(email, password)
        mail.select(folder)
        
        # Search for unread emails
        search_criteria = "UNSEEN" if unread_only else "ALL"
        status, messages = mail.search(None, search_criteria)
        
        if messages[0]:
            email_ids = messages[0].split()
            latest_email_id = email_ids[-1]
            
            status, msg_data = mail.fetch(latest_email_id, "(RFC822)")
            msg = msg_data[0][1]
            
            return {
                "triggered": True,
                "email_data": {
                    "raw_message": msg.decode('utf-8'),
                    "from": "parsed_from",  # Parse headers
                    "subject": "parsed_subject",
                    "body": "parsed_body"
                }
            }
        
        return {"triggered": False, "message": "No new emails"}
    
    except Exception as e:
        return {"error": str(e), "triggered": False}


def execute_file_trigger(run_id, node, input_data, context):
    """
    Trigger workflow when file uploaded or appears in folder
    
    Usage:
    {
        "type": "file_trigger",
        "config": {
            "watch_folder": "/uploads",
            "file_pattern": "*.csv",
            "trigger_on": "any_file" | "new_file" | "specific_name"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    watch_folder = cfg.get("watch_folder", "/uploads")
    file_pattern = cfg.get("file_pattern", "*")
    trigger_on = cfg.get("trigger_on", "any_file")
    
    try:
        import glob
        
        # Find matching files
        pattern = os.path.join(watch_folder, file_pattern)
        files = glob.glob(pattern)
        
        if files:
            latest_file = max(files, key=os.path.getctime)
            
            return {
                "triggered": True,
                "file_path": latest_file,
                "file_name": os.path.basename(latest_file),
                "file_size": os.path.getsize(latest_file),
                "modified_time": datetime.fromtimestamp(os.path.getmtime(latest_file)).isoformat()
            }
        
        return {"triggered": False, "message": "No matching files"}
    
    except Exception as e:
        return {"error": str(e), "triggered": False}


def execute_polling_trigger(run_id, node, input_data, context):
    """
    Poll an API endpoint periodically
    
    Usage:
    {
        "type": "polling_trigger",
        "config": {
            "url": "https://api.example.com/data",
            "method": "GET",
            "interval_minutes": 5,
            "last_check": "2024-01-01T00:00:00"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    url = cfg.get("url")
    method = cfg.get("method", "GET").upper()
    headers = cfg.get("headers", {})
    params = cfg.get("params", {})
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, params=params, timeout=10)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=params, timeout=10)
        else:
            return {"error": f"Unsupported method: {method}", "triggered": False}
        
        response.raise_for_status()
        
        return {
            "triggered": True,
            "data": response.json() if 'json' in response.headers.get('content-type', '') else response.text,
            "status_code": response.status_code
        }
    
    except Exception as e:
        return {"error": str(e), "triggered": False}


# ============================================================================
# CLOUD SERVICE NODES
# ============================================================================

def execute_google_sheets_node(run_id, node, input_data, context):
    """
    Read/write data to Google Sheets
    
    Usage:
    {
        "type": "google_sheets",
        "config": {
            "action": "read" | "write" | "append",
            "spreadsheet_id": "...",
            "sheet_name": "Sheet1",
            "range": "A1:C10",
            "values": [["Name", "Email", "Status"]]
        }
    }
    """
    cfg = node.get("config", {}) or {}
    action = cfg.get("action", "read")
    spreadsheet_id = cfg.get("spreadsheet_id")
    sheet_name = cfg.get("sheet_name", "Sheet1")
    range_name = cfg.get("range", "A1")
    values = cfg.get("values", [])
    
    try:
        # Requires: pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google.oauth2.service_account import Credentials as ServiceAccountCredentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        
        # Build service (use credentials from environment)
        service = build('sheets', 'v4')
        
        if action == "read":
            result = service.spreadsheets().values().get(
                spreadsheetId=spreadsheet_id,
                range=f"{sheet_name}!{range_name}"
            ).execute()
            
            return {
                "data": result.get('values', []),
                "status": "success"
            }
        
        elif action == "write":
            request = service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range=f"{sheet_name}!{range_name}",
                valueInputOption="USER_ENTERED",
                body={"values": values}
            )
            response = request.execute()
            
            return {
                "updated_cells": response.get('updatedCells'),
                "status": "success"
            }
        
        elif action == "append":
            request = service.spreadsheets().values().append(
                spreadsheetId=spreadsheet_id,
                range=f"{sheet_name}!{range_name}",
                valueInputOption="USER_ENTERED",
                body={"values": values}
            )
            response = request.execute()
            
            return {
                "appended_rows": response.get('updates', {}).get('updatedRows'),
                "status": "success"
            }
    
    except Exception as e:
        return {"error": str(e), "status": "failed"}


def execute_stripe_node(run_id, node, input_data, context):
    """
    Stripe payment processing
    
    Usage:
    {
        "type": "stripe",
        "config": {
            "action": "create_charge" | "create_customer" | "create_subscription",
            "amount": 1999,  // cents
            "currency": "usd",
            "customer_id": "cus_...",
            "card_token": "tok_..."
        }
    }
    
    Setup: pip install stripe
    Env var: STRIPE_SECRET_KEY
    """
    cfg = node.get("config", {}) or {}
    action = cfg.get("action")
    
    try:
        import stripe
        
        stripe.api_key = os.environ.get("STRIPE_SECRET_KEY")
        
        if action == "create_charge":
            amount = cfg.get("amount")
            currency = cfg.get("currency", "usd")
            source = cfg.get("source")  # token or customer_id
            description = cfg.get("description")
            
            charge = stripe.Charge.create(
                amount=amount,
                currency=currency,
                source=source,
                description=description
            )
            
            return {
                "charge_id": charge.id,
                "amount": charge.amount,
                "status": charge.status,
                "success": charge.status == "succeeded"
            }
        
        elif action == "create_customer":
            email = cfg.get("email")
            name = cfg.get("name")
            
            customer = stripe.Customer.create(
                email=email,
                name=name
            )
            
            return {
                "customer_id": customer.id,
                "email": customer.email,
                "success": True
            }
        
        elif action == "create_subscription":
            customer_id = cfg.get("customer_id")
            price_id = cfg.get("price_id")
            
            subscription = stripe.Subscription.create(
                customer=customer_id,
                items=[{"price": price_id}]
            )
            
            return {
                "subscription_id": subscription.id,
                "status": subscription.status,
                "success": True
            }
    
    except Exception as e:
        return {"error": str(e), "success": False}


def execute_aws_s3_node(run_id, node, input_data, context):
    """
    AWS S3 file operations
    
    Usage:
    {
        "type": "aws_s3",
        "config": {
            "action": "upload" | "download" | "list" | "delete",
            "bucket": "my-bucket",
            "key": "path/to/file.txt",
            "file_content": "..." // for upload
        }
    }
    
    Setup: pip install boto3
    Env vars: AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY
    """
    cfg = node.get("config", {}) or {}
    action = cfg.get("action")
    bucket = cfg.get("bucket")
    key = cfg.get("key")
    
    try:
        import boto3
        
        s3_client = boto3.client('s3')
        
        if action == "upload":
            content = cfg.get("file_content")
            s3_client.put_object(Bucket=bucket, Key=key, Body=content)
            
            return {
                "file": key,
                "bucket": bucket,
                "status": "uploaded",
                "success": True
            }
        
        elif action == "download":
            response = s3_client.get_object(Bucket=bucket, Key=key)
            content = response['Body'].read()
            
            return {
                "file": key,
                "content": content.decode('utf-8'),
                "size": response['ContentLength'],
                "success": True
            }
        
        elif action == "list":
            prefix = cfg.get("prefix", "")
            response = s3_client.list_objects_v2(Bucket=bucket, Prefix=prefix)
            
            files = [obj['Key'] for obj in response.get('Contents', [])]
            
            return {
                "bucket": bucket,
                "files": files,
                "count": len(files),
                "success": True
            }
        
        elif action == "delete":
            s3_client.delete_object(Bucket=bucket, Key=key)
            
            return {
                "file": key,
                "status": "deleted",
                "success": True
            }
    
    except Exception as e:
        return {"error": str(e), "success": False}


def execute_shopify_node(run_id, node, input_data, context):
    """
    Shopify e-commerce operations
    
    Usage:
    {
        "type": "shopify",
        "config": {
            "action": "get_orders" | "get_products" | "create_product" | "update_inventory",
            "status": "any" | "paid" | "pending"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    action = cfg.get("action")
    
    try:
        shopify_url = os.environ.get("SHOPIFY_URL")  # e.g., mystore.myshopify.com
        shopify_token = os.environ.get("SHOPIFY_ACCESS_TOKEN")
        
        headers = {
            "X-Shopify-Access-Token": shopify_token,
            "Content-Type": "application/json"
        }
        
        if action == "get_orders":
            status = cfg.get("status", "any")
            url = f"https://{shopify_url}/admin/api/2024-01/orders.json"
            
            params = {}
            if status != "any":
                params["financial_status"] = status
            
            response = requests.get(url, headers=headers, params=params)
            orders = response.json().get("orders", [])
            
            return {
                "orders": orders,
                "count": len(orders),
                "success": True
            }
        
        elif action == "get_products":
            url = f"https://{shopify_url}/admin/api/2024-01/products.json"
            response = requests.get(url, headers=headers)
            products = response.json().get("products", [])
            
            return {
                "products": products,
                "count": len(products),
                "success": True
            }
    
    except Exception as e:
        return {"error": str(e), "success": False}


# ============================================================================
# DATABASE OPERATIONS (Extended)
# ============================================================================

def execute_mysql_node(run_id, node, input_data, context):
    """
    MySQL database operations
    
    Usage:
    {
        "type": "mysql",
        "config": {
            "action": "query" | "insert" | "update" | "delete",
            "host": "localhost",
            "database": "mydb",
            "query": "SELECT * FROM users WHERE id = ?"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    action = cfg.get("action")
    host = cfg.get("host", "localhost")
    user = cfg.get("user", "root")
    password = cfg.get("password")
    database = cfg.get("database")
    
    try:
        import mysql.connector
        
        conn = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        cursor = conn.cursor(dictionary=True)
        
        if action == "query":
            query = cfg.get("query")
            params = cfg.get("params", [])
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            return {
                "results": results,
                "count": len(results),
                "success": True
            }
        
        elif action == "insert":
            table = cfg.get("table")
            data = cfg.get("data", {})
            columns = ", ".join(data.keys())
            placeholders = ", ".join(["%s"] * len(data))
            query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
            
            cursor.execute(query, list(data.values()))
            conn.commit()
            
            return {
                "inserted_id": cursor.lastrowid,
                "rows_affected": cursor.rowcount,
                "success": True
            }
        
        elif action == "update":
            table = cfg.get("table")
            data = cfg.get("data", {})
            where = cfg.get("where", {})
            
            set_clause = ", ".join([f"{k}=%s" for k in data.keys()])
            where_clause = " AND ".join([f"{k}=%s" for k in where.keys()])
            query = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
            
            cursor.execute(query, list(data.values()) + list(where.values()))
            conn.commit()
            
            return {
                "rows_affected": cursor.rowcount,
                "success": True
            }
        
        elif action == "delete":
            table = cfg.get("table")
            where = cfg.get("where", {})
            
            where_clause = " AND ".join([f"{k}=%s" for k in where.keys()])
            query = f"DELETE FROM {table} WHERE {where_clause}"
            
            cursor.execute(query, list(where.values()))
            conn.commit()
            
            return {
                "rows_affected": cursor.rowcount,
                "success": True
            }
        
        cursor.close()
        conn.close()
    
    except Exception as e:
        return {"error": str(e), "success": False}


def execute_mongodb_node(run_id, node, input_data, context):
    """
    MongoDB document operations
    
    Usage:
    {
        "type": "mongodb",
        "config": {
            "action": "find" | "insert" | "update" | "delete",
            "uri": "mongodb://localhost:27017",
            "database": "mydb",
            "collection": "users"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    action = cfg.get("action")
    uri = cfg.get("uri", "mongodb://localhost:27017")
    database = cfg.get("database")
    collection = cfg.get("collection")
    
    try:
        from pymongo import MongoClient
        
        client = MongoClient(uri)
        db = client[database]
        coll = db[collection]
        
        if action == "find":
            query = cfg.get("query", {})
            results = list(coll.find(query))
            
            # Convert ObjectId to string for JSON serialization
            for result in results:
                if '_id' in result:
                    result['_id'] = str(result['_id'])
            
            return {
                "results": results,
                "count": len(results),
                "success": True
            }
        
        elif action == "insert":
            document = cfg.get("document", {})
            result = coll.insert_one(document)
            
            return {
                "inserted_id": str(result.inserted_id),
                "success": True
            }
        
        elif action == "update":
            query = cfg.get("query", {})
            update = cfg.get("update", {}}
            result = coll.update_one(query, {"$set": update})
            
            return {
                "matched_count": result.matched_count,
                "modified_count": result.modified_count,
                "success": True
            }
        
        elif action == "delete":
            query = cfg.get("query", {})
            result = coll.delete_one(query)
            
            return {
                "deleted_count": result.deleted_count,
                "success": True
            }
        
        client.close()
    
    except Exception as e:
        return {"error": str(e), "success": False}


# ============================================================================
# DATA TRANSFORMATION NODES (Advanced)
# ============================================================================

def execute_javascript_node(run_id, node, input_data, context):
    """
    Execute custom JavaScript code (Python eval)
    
    Usage:
    {
        "type": "javascript",
        "config": {
            "code": "return input.value * 2;"
        }
    }
    WARNING: Only execute trusted code!
    """
    cfg = node.get("config", {}) or {}
    code = cfg.get("code", "")
    
    try:
        # Create safe execution environment
        safe_dict = {
            "input": input_data,
            "len": len,
            "str": str,
            "int": int,
            "float": float,
            "abs": abs,
            "max": max,
            "min": min,
            "sum": sum,
            "list": list,
            "dict": dict,
            "json": json
        }
        
        # Execute code (DANGEROUS - validate code beforehand!)
        result = eval(code, {"__builtins__": {}}, safe_dict)
        
        return {
            "result": result,
            "success": True
        }
    
    except Exception as e:
        return {"error": str(e), "success": False}


def execute_csv_parser_node(run_id, node, input_data, context):
    """
    Parse CSV data
    
    Usage:
    {
        "type": "csv_parser",
        "config": {
            "csv_content": "name,email,age\\nJohn,john@example.com,30",
            "delimiter": ",",
            "has_header": true
        }
    }
    """
    cfg = node.get("config", {}) or {}
    csv_content = cfg.get("csv_content", "")
    delimiter = cfg.get("delimiter", ",")
    has_header = cfg.get("has_header", True)
    
    try:
        import csv
        from io import StringIO
        
        reader = csv.DictReader(StringIO(csv_content), delimiter=delimiter)
        rows = list(reader) if has_header else list(csv.reader(StringIO(csv_content), delimiter=delimiter))
        
        return {
            "rows": rows,
            "count": len(rows),
            "success": True
        }
    
    except Exception as e:
        return {"error": str(e), "success": False}


def execute_regex_node(run_id, node, input_data, context):
    """
    Regular expression matching and extraction
    
    Usage:
    {
        "type": "regex",
        "config": {
            "text": "My email is john@example.com",
            "pattern": r"([a-z0-9]+@[a-z0-9.]+)",
            "action": "match" | "findall" | "replace"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    text = cfg.get("text", str(input_data))
    pattern = cfg.get("pattern", "")
    action = cfg.get("action", "match")
    
    try:
        import re
        
        if action == "match":
            match = re.search(pattern, text)
            if match:
                return {
                    "matched": True,
                    "groups": match.groups(),
                    "full_match": match.group(0),
                    "success": True
                }
            return {"matched": False, "success": True}
        
        elif action == "findall":
            matches = re.findall(pattern, text)
            return {
                "matches": matches,
                "count": len(matches),
                "success": True
            }
        
        elif action == "replace":
            replacement = cfg.get("replacement", "")
            result = re.sub(pattern, replacement, text)
            return {
                "result": result,
                "success": True
            }
    
    except Exception as e:
        return {"error": str(e), "success": False}


# ============================================================================
# ADVANCED FEATURES
# ============================================================================

def execute_openai_node(run_id, node, input_data, context):
    """
    Call OpenAI API (GPT-4, GPT-3.5, etc.)
    
    Usage:
    {
        "type": "openai",
        "config": {
            "prompt": "Summarize this: ...",
            "model": "gpt-4",
            "temperature": 0.7,
            "max_tokens": 200
        }
    }
    """
    cfg = node.get("config", {}) or {}
    prompt = cfg.get("prompt", "")
    model = cfg.get("model", "gpt-3.5-turbo")
    temperature = cfg.get("temperature", 0.7)
    max_tokens = cfg.get("max_tokens", 500)
    
    try:
        from openai import OpenAI
        
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            return {"error": "Missing OPENAI_API_KEY", "success": False}
        
        client = OpenAI(api_key=api_key)
        
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return {
            "response": response.choices[0].message.content,
            "tokens_used": response.usage.total_tokens,
            "success": True
        }
    
    except Exception as e:
        return {"error": str(e), "success": False}


def execute_pdf_generator_node(run_id, node, input_data, context):
    """
    Generate PDF from HTML
    
    Usage:
    {
        "type": "pdf_generator",
        "config": {
            "html_content": "<h1>Invoice</h1><p>Total: $100</p>",
            "filename": "invoice.pdf"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    html_content = cfg.get("html_content", "")
    filename = cfg.get("filename", "output.pdf")
    
    try:
        from weasyprint import HTML
        from io import BytesIO
        
        # Generate PDF
        pdf_bytes = HTML(string=html_content).write_pdf()
        
        # Save or return
        output_path = os.path.join("/tmp", filename)
        with open(output_path, "wb") as f:
            f.write(pdf_bytes)
        
        return {
            "pdf_path": output_path,
            "filename": filename,
            "size": len(pdf_bytes),
            "success": True
        }
    
    except Exception as e:
        return {"error": str(e), "success": False}


def execute_image_resize_node(run_id, node, input_data, context):
    """
    Resize and process images
    
    Usage:
    {
        "type": "image_resize",
        "config": {
            "image_path": "/path/to/image.jpg",
            "width": 800,
            "height": 600,
            "output_path": "/path/to/resized.jpg"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    image_path = cfg.get("image_path")
    width = cfg.get("width", 800)
    height = cfg.get("height", 600)
    output_path = cfg.get("output_path")
    
    try:
        from PIL import Image
        
        img = Image.open(image_path)
        img_resized = img.resize((width, height), Image.Resampling.LANCZOS)
        img_resized.save(output_path)
        
        return {
            "output_path": output_path,
            "original_size": img.size,
            "new_size": (width, height),
            "success": True
        }
    
    except Exception as e:
        return {"error": str(e), "success": False}


# ============================================================================
# UTILITY / HELPER NODES
# ============================================================================

def execute_delay_node(run_id, node, input_data, context):
    """Pause execution"""
    cfg = node.get("config", {}) or {}
    delay_seconds = cfg.get("delay_seconds", 1)
    
    try:
        import time
        time.sleep(delay_seconds)
        return {"delayed_by": delay_seconds, "input": input_data}
    except Exception as e:
        return {"error": str(e), "input": input_data}


def execute_merge_node(run_id, node, input_data, context):
    """Merge multiple data sources"""
    cfg = node.get("config", {}) or {}
    merge_arrays = cfg.get("merge_arrays", False)
    
    # This would typically merge outputs from multiple incoming nodes
    return {"merged_data": input_data, "success": True}


def execute_http_request_node(run_id, node, input_data, context):
    """Generic HTTP request (GET, POST, PUT, DELETE)"""
    cfg = node.get("config", {}) or {}
    url = cfg.get("url")
    method = cfg.get("method", "GET").upper()
    headers = cfg.get("headers", {})
    body = cfg.get("body", {})
    params = cfg.get("params", {})
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, params=params, timeout=30)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=body, timeout=30)
        elif method == "PUT":
            response = requests.put(url, headers=headers, json=body, timeout=30)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers, timeout=30)
        else:
            return {"error": f"Unsupported method: {method}"}
        
        return {
            "status_code": response.status_code,
            "data": response.json() if 'json' in response.headers.get('content-type', '') else response.text,
            "success": response.status_code < 400
        }
    except Exception as e:
        return {"error": str(e), "success": False}


# ============================================================================
# END OF IMPLEMENTATIONS
# ============================================================================

"""
To integrate these into napp.py, add to execute_node_logic():

Additional nodes to add:
    elif node_type == "email_trigger":
        return execute_email_trigger(run_id, node, input_data, context)
    
    elif node_type == "file_trigger":
        return execute_file_trigger(run_id, node, input_data, context)
    
    elif node_type == "polling_trigger":
        return execute_polling_trigger(run_id, node, input_data, context)
    
    elif node_type == "google_sheets":
        return execute_google_sheets_node(run_id, node, input_data, context)
    
    elif node_type == "stripe":
        return execute_stripe_node(run_id, node, input_data, context)
    
    elif node_type == "aws_s3":
        return execute_aws_s3_node(run_id, node, input_data, context)
    
    elif node_type == "shopify":
        return execute_shopify_node(run_id, node, input_data, context)
    
    elif node_type == "mysql":
        return execute_mysql_node(run_id, node, input_data, context)
    
    elif node_type == "mongodb":
        return execute_mongodb_node(run_id, node, input_data, context)
    
    elif node_type == "javascript":
        return execute_javascript_node(run_id, node, input_data, context)
    
    elif node_type == "csv_parser":
        return execute_csv_parser_node(run_id, node, input_data, context)
    
    elif node_type == "regex":
        return execute_regex_node(run_id, node, input_data, context)
    
    elif node_type == "openai":
        return execute_openai_node(run_id, node, input_data, context)
    
    elif node_type == "pdf_generator":
        return execute_pdf_generator_node(run_id, node, input_data, context)
    
    elif node_type == "image_resize":
        return execute_image_resize_node(run_id, node, input_data, context)
    
    elif node_type == "delay":
        return execute_delay_node(run_id, node, input_data, context)
    
    elif node_type == "merge":
        return execute_merge_node(run_id, node, input_data, context)
    
    elif node_type == "http_request":
        return execute_http_request_node(run_id, node, input_data, context)
"""
