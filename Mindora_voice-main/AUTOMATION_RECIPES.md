# 🎯 REAL-WORLD AUTOMATION RECIPES

Complete automation workflows you can build with your N8N agent

---

## 1️⃣ E-COMMERCE ORDER AUTOMATION

**Trigger:** New order in Shopify
**Actions:** Get customer, Check inventory, Send email, Create shipping label
**Result:** Fully automated order fulfillment

### Workflow Configuration:

```json
{
    "name": "Shopify Order Automation",
    "nodes": [
        {
            "id": "1",
            "type": "webhook_trigger",
            "config": {"path": "/shopify/orders"}
        },
        {
            "id": "2",
            "type": "if",
            "config": {
                "condition": "input.total_price > 100",
                "then_node": "3",
                "else_node": "4"
            }
        },
        {
            "id": "3",
            "type": "email_send",
            "config": {"to": "input.customer.email", "subject": "VIP Order Confirmed"}
        },
        {
            "id": "4",
            "type": "slack_send",
            "config": {"channel": "#orders", "message": "New order: {input.id}"}
        }
    ],
    "edges": [
        {"from": "1", "to": "2"},
        {"from": "2", "to": "3"},
        {"from": "2", "to": "4"}
    ]
}
```

---

## 2️⃣ LEAD MANAGEMENT & CRM

**Trigger:** Form submission
**Actions:** Validate, Check duplicates, Create Salesforce contact, Notify sales
**Result:** Automated lead capture

```json
{
    "name": "Lead Capture Automation",
    "nodes": [
        {"id": "1", "type": "webhook_trigger", "config": {"path": "/leads"}},
        {"id": "2", "type": "regex", "config": {"pattern": "email_validation"}},
        {"id": "3", "type": "if", "config": {"condition": "valid"}},
        {"id": "4", "type": "http_request", "config": {"url": "salesforce_api"}},
        {"id": "5", "type": "email_send", "config": {"subject": "Welcome"}},
        {"id": "6", "type": "slack_send", "config": {"channel": "#sales"}}
    ],
    "edges": [
        {"from": "1", "to": "2"},
        {"from": "2", "to": "3"},
        {"from": "3", "to": "4"},
        {"from": "4", "to": "5"},
        {"from": "5", "to": "6"}
    ]
}
```

---

## 3️⃣ DAILY REPORTING AUTOMATION

**Trigger:** Daily schedule (2 AM)
**Actions:** Query database, Transform data, Generate PDF, Email report
**Result:** Automated reports every morning

```json
{
    "name": "Daily Sales Report",
    "nodes": [
        {"id": "1", "type": "cron_trigger", "config": {"expression": "0 2 * * *"}},
        {"id": "2", "type": "mysql", "config": {"query": "SELECT * FROM orders"}},
        {"id": "3", "type": "javascript", "config": {"code": "process data"}},
        {"id": "4", "type": "pdf_generator", "config": {"html": "report template"}},
        {"id": "5", "type": "email_send", "config": {"to": "stakeholders@company.com"}}
    ],
    "edges": [
        {"from": "1", "to": "2"},
        {"from": "2", "to": "3"},
        {"from": "3", "to": "4"},
        {"from": "4", "to": "5"}
    ]
}
```

---

## 4️⃣ CUSTOMER FEEDBACK SENTIMENT ANALYSIS

**Trigger:** New review/feedback
**Actions:** Analyze sentiment with AI, Route to appropriate team
**Result:** Automated customer response

```json
{
    "name": "Feedback Automation",
    "nodes": [
        {"id": "1", "type": "webhook_trigger", "config": {"path": "/feedback"}},
        {"id": "2", "type": "ai_gemini", "config": {"prompt": "analyze sentiment"}},
        {"id": "3", "type": "switch", "config": {"expression": "sentiment"}},
        {"id": "4", "type": "slack_send", "config": {"channel": "#support"}},
        {"id": "5", "type": "email_send", "config": {"subject": "Thank you"}},
        {"id": "6", "type": "mongodb", "config": {"action": "insert"}}
    ],
    "edges": [
        {"from": "1", "to": "2"},
        {"from": "2", "to": "3"},
        {"from": "3", "to": "4"},
        {"from": "3", "to": "5"},
        {"from": "4", "to": "6"},
        {"from": "5", "to": "6"}
    ]
}
```

---

## 5️⃣ STRIPE PAYMENT PROCESSING

**Trigger:** Payment received
**Actions:** Create invoice, Update inventory, Send confirmation
**Result:** Automated payment fulfillment

```json
{
    "name": "Payment Processing",
    "nodes": [
        {"id": "1", "type": "stripe_trigger", "config": {"event": "payment_succeeded"}},
        {"id": "2", "type": "mysql", "config": {"action": "insert", "table": "invoices"}},
        {"id": "3", "type": "pdf_generator", "config": {"html": "invoice template"}},
        {"id": "4", "type": "email_send", "config": {"subject": "Invoice"}},
        {"id": "5", "type": "slack_send", "config": {"channel": "#fulfillment"}}
    ],
    "edges": [
        {"from": "1", "to": "2"},
        {"from": "2", "to": "3"},
        {"from": "3", "to": "4"},
        {"from": "4", "to": "5"}
    ]
}
```

---

## 🔧 How to Deploy These

### Via Voice Command:
```powershell
$token = "your_jwt_token"
$headers = @{"Authorization" = "Bearer $token"}

$body = @{
    "command" = "create workflow: when order arrives, check inventory, send email"
} | ConvertTo-Json

Invoke-WebRequest 'http://localhost:5000/api/voice-command' `
    -Method POST -Headers $headers -Body $body -UseBasicParsing
```

### Via API:
```powershell
$workflow = @{
    "name" = "My Automation"
    "nodes" = @(...)
    "edges" = @(...)
} | ConvertTo-Json

Invoke-WebRequest 'http://localhost:5000/api/workflow' `
    -Method POST -Headers $headers -Body $workflow -UseBasicParsing
```

---

## 📋 24 Common Automation Patterns

| Pattern | Trigger | Action | Use Case |
|---------|---------|--------|----------|
| Order processing | Webhook | Email + DB update | E-commerce |
| Lead capture | Form submit | Salesforce + Slack | Sales |
| Daily reports | Cron (2AM) | Query + PDF + Email | Analytics |
| Feedback handling | Webhook | AI analysis + Route | Support |
| Payment processing | Stripe | Invoice + Email | Billing |
| Data sync | Cron hourly | API → Database | Integration |
| File processing | File upload | Parse + Transform | Data ops |
| Alert system | Error trigger | Slack + SMS | Monitoring |
| Document generation | Trigger | Template + PDF | Operations |
| Backup automation | Cron daily | Export + S3 | DevOps |
| Email broadcast | Manual | Send to list | Marketing |
| SMS reminders | Cron | Query + SMS send | Engagement |
| Duplicate detection | Webhook | Check + Log | Data quality |
| Auto-tagging | Webhook | AI classify + DB | Organization |
| Status updates | Cron | Check → Update | Workflow |
| CSV import | File upload | Parse + Insert | Data loading |
| Google Sheets sync | Cron | Read → Upload | Reporting |
| Social media post | Schedule | Generate + Post | Marketing |
| Inventory alert | Cron | Check → Alert | Supply chain |
| Customer enrichment | User add | Lookup + Merge | CRM |
| Contract generation | Form submit | Template + Email | Contracts |
| Survey distribution | Event | Send + Track | Feedback |
| Approval workflow | Submit | Queue + Notify | Process |
| Scheduled cleanup | Cron | Delete old | Maintenance |

---

**Pick your automation, customize it for your business, and deploy in minutes!** 🚀
