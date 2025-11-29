# HTML шаблон головної сторінки
HOME_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>WhatsApp Bot</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .container { 
            background: white; 
            padding: 60px 40px; 
            border-radius: 20px; 
            box-shadow: 0 20px 60px rgba(0,0,0,0.3); 
            max-width: 500px; 
            width: 100%;
            text-align: center;
        }
        h1 { 
            color: #333; 
            margin-bottom: 20px; 
            font-size: 32px; 
        }
        .subtitle { 
            color: #666; 
            margin-bottom: 40px; 
            font-size: 16px;
        }
        .admin-link {
            display: inline-block;
            padding: 20px 50px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            text-decoration: none;
            border-radius: 12px;
            font-weight: bold;
            font-size: 20px;
            transition: transform 0.2s, box-shadow 0.2s;
            min-width: 280px;
        }
        .admin-link:hover {
            transform: translateY(-3px);
            box-shadow: 0 15px 35px rgba(102, 126, 234, 0.5);
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 WhatsApp Bot</h1>
        <p class="subtitle">Система управління ботом</p>
        <a href="/admin/login" class="admin-link">📊 Перейти в Admin Panel</a>
    </div>
</body>
</html>
'''

# HTML шаблон сторінки входу
LOGIN_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Admin Login - WhatsApp Bot</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .login-container {
            background: white;
            padding: 48px;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.2);
            width: 100%;
            max-width: 400px;
        }
        .logo {
            text-align: center;
            margin-bottom: 32px;
        }
        .logo h1 {
            font-size: 28px;
            font-weight: 600;
            color: #333;
            margin-bottom: 8px;
        }
        .logo p {
            color: #666;
            font-size: 14px;
        }
        .form-group {
            margin-bottom: 24px;
        }
        label {
            display: block;
            color: #333;
            font-weight: 500;
            margin-bottom: 8px;
            font-size: 14px;
        }
        input[type="text"],
        input[type="password"] {
            width: 100%;
            padding: 12px 16px;
            border: 2px solid #e5e7eb;
            border-radius: 8px;
            font-size: 15px;
            transition: all 0.2s;
        }
        input[type="text"]:focus,
        input[type="password"]:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        button {
            width: 100%;
            padding: 14px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
        }
        button:active {
            transform: translateY(0);
        }
        .error {
            background: #fee2e2;
            color: #991b1b;
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-size: 14px;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="login-container">
        <div class="logo">
            <h1>📊 Admin Panel</h1>
            <p>Вхід в систему</p>
        </div>
        
        <div id="error-message" class="error" style="display: none;"></div>
        
        <form method="POST" action="/admin/login" onsubmit="return validateForm()">
            <div class="form-group">
                <label for="username">Логін</label>
                <input type="text" id="username" name="username" required autofocus>
            </div>
            
            <div class="form-group">
                <label for="password">Пароль</label>
                <input type="password" id="password" name="password" required>
            </div>
            
            <button type="submit">Увійти</button>
        </form>
    </div>
    
    <script>
        function validateForm() {
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            const errorDiv = document.getElementById('error-message');
            
            if (!username || !password) {
                errorDiv.textContent = 'Будь ласка, заповніть всі поля';
                errorDiv.style.display = 'block';
                return false;
            }
            
            return true;
        }
        
        // Показати помилку якщо вона є в URL
        const urlParams = new URLSearchParams(window.location.search);
        const error = urlParams.get('error');
        if (error) {
            document.getElementById('error-message').textContent = decodeURIComponent(error);
            document.getElementById('error-message').style.display = 'block';
        }
    </script>
</body>
</html>
'''

# HTML шаблон адмін-панелі
ADMIN_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Admin Panel - WhatsApp Bot</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: #f8fafc;
            color: #1e293b;
        }
        .header {
            background: white;
            border-bottom: 1px solid #e2e8f0;
            padding: 20px 0;
            margin-bottom: 32px;
        }
        .header-content {
            max-width: 1400px;
            margin: 0 auto;
            padding: 0 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .header h1 {
            font-size: 24px;
            font-weight: 600;
            color: #0f172a;
        }
        .logout-btn {
            padding: 8px 16px;
            background: #ef4444;
            color: white;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 500;
            transition: background 0.2s;
            text-decoration: none;
            display: inline-block;
        }
        .logout-btn:hover {
            background: #dc2626;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 0 24px 32px;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 20px;
            margin-bottom: 32px;
        }
        .stat-card {
            background: white;
            padding: 24px;
            border-radius: 12px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
            border: 1px solid #e2e8f0;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .stat-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }
        .stat-card h3 {
            color: #64748b;
            font-size: 13px;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 12px;
        }
        .stat-card .number {
            font-size: 32px;
            font-weight: 700;
            color: #0f172a;
        }
        .stat-card .number.revenue {
            color: #25D366;
        }
        .tabs {
            display: flex;
            gap: 8px;
            margin-bottom: 24px;
            border-bottom: 2px solid #e2e8f0;
        }
        .tab {
            padding: 12px 24px;
            background: transparent;
            border: none;
            cursor: pointer;
            font-size: 15px;
            font-weight: 500;
            color: #64748b;
            position: relative;
            transition: color 0.2s;
        }
        .tab:hover {
            color: #0f172a;
        }
        .tab.active {
            color: #667eea;
        }
        .tab.active::after {
            content: '';
            position: absolute;
            bottom: -2px;
            left: 0;
            right: 0;
            height: 2px;
            background: #667eea;
        }
        .tab-content {
            display: none;
        }
        .tab-content.active {
            display: block;
        }
        .table-wrapper {
            background: white;
            border-radius: 12px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
            border: 1px solid #e2e8f0;
            overflow: hidden;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        thead {
            background: #f8fafc;
            border-bottom: 2px solid #e2e8f0;
        }
        th {
            padding: 16px;
            text-align: left;
            font-size: 12px;
            font-weight: 600;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        td {
            padding: 16px;
            border-bottom: 1px solid #f1f5f9;
            font-size: 14px;
            color: #334155;
        }
        tbody tr {
            transition: background 0.2s;
        }
        tbody tr:hover {
            background: #f8fafc;
        }
        tbody tr:last-child td {
            border-bottom: none;
        }
        .status {
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
            display: inline-block;
        }
        .status.lead {
            background: #fef3c7;
            color: #92400e;
        }
        .status.paid {
            background: #d1fae5;
            color: #065f46;
        }
        .status.active {
            background: #dbeafe;
            color: #1e40af;
        }
        .status.completed {
            background: #d1fae5;
            color: #065f46;
        }
        .empty-state {
            text-align: center;
            padding: 48px;
            color: #94a3b8;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="header-content">
            <div>
                <h1>📊 Admin Panel</h1>
                <p style="color: #64748b; font-size: 14px; margin-top: 4px;">Привіт, адміністратор 👋</p>
            </div>
            <div style="display: flex; gap: 12px; align-items: center;">
                <button onclick="checkHealth()" style="padding: 8px 16px; background: #10b981; color: white; border: none; border-radius: 6px; cursor: pointer; font-size: 14px; font-weight: 500; transition: background 0.2s;">❤️ Health Check</button>
                <a href="/admin/logout" class="logout-btn">Вийти</a>
            </div>
        </div>
    </div>
    
    <!-- Health Check Modal -->
    <div id="health-modal" style="position:fixed;inset:0;background:rgba(15,23,42,.5);display:none;align-items:center;justify-content:center;padding:16px;z-index:50;">
        <div style="background:white;width:100%;max-width:500px;border-radius:12px;box-shadow:0 20px 60px rgba(0,0,0,.25);overflow:hidden;">
            <div style="padding:16px 20px;border-bottom:1px solid #e2e8f0;display:flex;align-items:center;justify-content:space-between;">
                <h3 style="margin:0;color:#0f172a;font-size:18px;">❤️ System Health Check</h3>
                <button onclick="closeHealthModal()" style="background:transparent;border:none;font-size:20px;color:#64748b;cursor:pointer;">×</button>
            </div>
            <div style="padding:20px;" id="health-content">
                <div style="text-align:center;padding:20px;">
                    <div class="loader" style="border:3px solid #f3f4f6;border-top:3px solid #667eea;border-radius:50%;width:40px;height:40px;animation:spin 1s linear infinite;margin:0 auto;"></div>
                    <p style="margin-top:16px;color:#64748b;">Checking system health...</p>
                </div>
            </div>
        </div>
    </div>
    <style>
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
    
    <div class="container">
        <div class="stats">
            <div class="stat-card">
                <h3>Всього користувачів</h3>
                <div class="number" id="total-users">0</div>
            </div>
            <div class="stat-card">
                <h3>Ліди</h3>
                <div class="number" id="total-leads">0</div>
            </div>
            <div class="stat-card">
                <h3>Оплачені</h3>
                <div class="number" id="total-paid">0</div>
            </div>
            <div class="stat-card">
                <h3>Дохід</h3>
                <div class="number revenue" id="total-revenue">$0</div>
            </div>
        </div>
        
        <div class="tabs">
            <button class="tab active" onclick="showTab('users')">Користувачі</button>
            <button class="tab" onclick="showTab('payments')">Платежі</button>
            <button class="tab" onclick="showTab('grant')">Надати доступ</button>
            <button class="tab" onclick="showTab('back')">Курс: Спина</button>
            <button class="tab" onclick="showTab('neck')">Курс: Шия</button>
            <button class="tab" onclick="showTab('statistics')">📊 Статистика</button>
            <button class="tab" onclick="showTab('messages')">💬 Повідомлення</button>
            <button class="tab" onclick="showTab('logs')">📝 Логи</button>
            <button class="tab" onclick="showTab('audit')">🔍 Audit Log</button>
            <button class="tab" onclick="showTab('export')">📤 Експорт</button>
        </div>
        
        <div id="users-tab" class="tab-content active">
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Телефон</th>
                            <th>Ім'я</th>
                            <th>Email</th>
                            <th>Проблема</th>
                            <th>Статус</th>
                            <th>День</th>
                            <th>Доступ</th>
                            <th>UTM</th>
                            <th>Реєстрація</th>
                            <th>Остання активність</th>
                            <th>Теги</th>
                            <th></th>
                        </tr>
                    </thead>
                    <tbody id="users-table"></tbody>
                </table>
            </div>
        </div>
        
        <div id="payments-tab" class="tab-content">
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Телефон</th>
                            <th>Сума</th>
                            <th>Курс</th>
                            <th>Статус</th>
                            <th>Дата</th>
                        </tr>
                    </thead>
                    <tbody id="payments-table"></tbody>
                </table>
            </div>
        </div>
        
        <div id="grant-tab" class="tab-content">
            <div style="display:flex;gap:24px;margin-bottom:24px;">
                <div style="background:white;padding:32px;border-radius:12px;flex:1;box-shadow:0 1px 3px rgba(0,0,0,0.05);border:1px solid #e2e8f0;">
                    <h2 style="margin-bottom:24px;color:#0f172a;">➕ Надати доступ</h2>
                    <form id="grant-access-form" style="display:flex;flex-direction:column;gap:16px;">
                        <div>
                            <label style="display:block;margin-bottom:8px;font-weight:500;color:#334155;">Номер телефону (з кодом країни)</label>
                            <input type="tel" id="grant-phone" placeholder="380123456789" required
                                style="width:100%;padding:12px;border:2px solid #e5e7eb;border-radius:8px;font-size:15px;">
                        </div>
                        <div>
                            <label style="display:block;margin-bottom:8px;font-weight:500;color:#334155;">Курс</label>
                            <select id="grant-course" required
                                style="width:100%;padding:12px;border:2px solid #e5e7eb;border-radius:8px;font-size:15px;">
                                <option value="">Оберіть курс</option>
                                <option value="back">Курс: Спина (21 день)</option>
                                <option value="neck">Курс: Шия (14 днів)</option>
                            </select>
                        </div>
                        <button type="submit"
                            style="padding:14px;background:linear-gradient(135deg, #667eea 0%, #764ba2 100%);color:white;border:none;border-radius:8px;font-size:15px;font-weight:600;cursor:pointer;margin-top:8px;">
                            ✅ Надати доступ
                        </button>
                    </form>
                    <div id="grant-result" style="margin-top:16px;padding:12px;border-radius:8px;display:none;"></div>
                </div>
            </div>
            
            <div style="background:white;padding:32px;border-radius:12px;box-shadow:0 1px 3px rgba(0,0,0,0.05);border:1px solid #e2e8f0;">
                <h2 style="margin-bottom:24px;color:#0f172a;">👥 Користувачі з доступами</h2>
                <div class="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                <th>Телефон</th>
                                <th>Ім'я</th>
                                <th>Email</th>
                                <th>Доступ до курсів</th>
                                <th>День (Спина)</th>
                                <th>День (Шия)</th>
                                <th>Статус</th>
                                <th>Дата реєстрації</th>
                                <th></th>
                            </tr>
                        </thead>
                        <tbody id="users-with-access-table"></tbody>
                    </table>
                </div>
            </div>
        </div>

        <div id="back-tab" class="tab-content">
            <div class="table-wrapper" style="margin-bottom:16px;">
                <table>
                    <thead>
                        <tr>
                            <th>День</th>
                            <th>Назва</th>
                            <th>Відео</th>
                            <th>Текст</th>
                            <th></th>
                        </tr>
                    </thead>
                    <tbody id="back-lessons"></tbody>
                </table>
            </div>
        </div>

        <div id="neck-tab" class="tab-content">
            <div class="table-wrapper" style="margin-bottom:16px;">
                <table>
                    <thead>
                        <tr>
                            <th>День</th>
                            <th>Назва</th>
                            <th>Відео</th>
                            <th>Текст</th>
                            <th></th>
                        </tr>
                    </thead>
                    <tbody id="neck-lessons"></tbody>
                </table>
            </div>
        </div>
        
        <div id="statistics-tab" class="tab-content">
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-bottom:24px;">
                <div class="stat-card">
                    <h3>Конверсія по воронкам</h3>
                    <div id="funnel-conversion" style="margin-top:16px;">
                        <div>Довга: <span id="long-funnel">0</span></div>
                        <div>Коротка: <span id="short-funnel">0</span></div>
                    </div>
                </div>
                <div class="stat-card">
                    <h3>Продажі за період</h3>
                    <div id="sales-chart" style="margin-top:16px;min-height:200px;">
                        <canvas id="salesChart"></canvas>
                    </div>
                </div>
            </div>
            <div class="stat-card">
                <h3>Активність користувачів</h3>
                <div id="activity-stats" style="margin-top:16px;"></div>
            </div>
        </div>
        
        <div id="messages-tab" class="tab-content">
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Ключ</th>
                            <th>Текст (UA)</th>
                            <th>Текст (ES)</th>
                            <th>Оновлено</th>
                            <th></th>
                        </tr>
                    </thead>
                    <tbody id="messages-table"></tbody>
                </table>
            </div>
        </div>
        
        <div id="logs-tab" class="tab-content">
            <div class="table-wrapper" style="max-height:600px;overflow-y:auto;">
                <table>
                    <thead>
                        <tr>
                            <th>Дата</th>
                            <th>Рівень</th>
                            <th>Модуль</th>
                            <th>Повідомлення</th>
                        </tr>
                    </thead>
                    <tbody id="logs-table"></tbody>
                </table>
            </div>
        </div>
        
        <div id="audit-tab" class="tab-content">
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Дата</th>
                            <th>Таблиця</th>
                            <th>Запис ID</th>
                            <th>Дія</th>
                            <th>Хто змінив</th>
                            <th>Старе значення</th>
                            <th>Нове значення</th>
                        </tr>
                    </thead>
                    <tbody id="audit-table"></tbody>
                </table>
            </div>
        </div>
        
        <div id="export-tab" class="tab-content">
            <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(300px, 1fr));gap:24px;">
                <div class="stat-card">
                    <h3>Експорт користувачів</h3>
                    <p style="margin:16px 0;color:#64748b;">Завантажити всіх користувачів в CSV або Excel формат</p>
                    <button onclick="exportUsers('csv')" style="padding:12px 24px;background:#667eea;color:white;border:none;border-radius:8px;cursor:pointer;margin-right:8px;">📄 CSV</button>
                    <button onclick="exportUsers('excel')" style="padding:12px 24px;background:#25D366;color:white;border:none;border-radius:8px;cursor:pointer;">📊 Excel</button>
                </div>
                <div class="stat-card">
                    <h3>Експорт платежів</h3>
                    <p style="margin:16px 0;color:#64748b;">Завантажити всі платежі в CSV або Excel формат</p>
                    <button onclick="exportPayments('csv')" style="padding:12px 24px;background:#667eea;color:white;border:none;border-radius:8px;cursor:pointer;margin-right:8px;">📄 CSV</button>
                    <button onclick="exportPayments('excel')" style="padding:12px 24px;background:#25D366;color:white;border:none;border-radius:8px;cursor:pointer;">📊 Excel</button>
                </div>
            </div>
        </div>
        
        <!-- Modal: Edit Lesson -->
        <div id="lesson-modal" style="position:fixed;inset:0;background:rgba(15,23,42,.5);display:none;align-items:center;justify-content:center;padding:16px;z-index:50;">
            <div style="background:white;width:100%;max-width:720px;border-radius:12px;box-shadow:0 20px 60px rgba(0,0,0,.25);overflow:hidden;">
                <div style="padding:16px 20px;border-bottom:1px solid #e2e8f0;display:flex;align-items:center;justify-content:space-between;">
                    <h3 style="margin:0;color:#0f172a;font-size:18px;">Редагувати урок</h3>
                    <button onclick="closeLessonModal()" style="background:transparent;border:none;font-size:20px;color:#64748b;cursor:pointer;">×</button>
                </div>
                <div style="padding:16px 20px;">
                    <input type="hidden" id="modal-lesson-id">
                    <input type="hidden" id="modal-course">
                    <div style="display:grid;grid-template-columns:140px 1fr;gap:12px;align-items:center;margin-bottom:10px;">
                        <label>День</label>
                        <div id="modal-day-text" style="padding:10px;border:2px solid #e5e7eb;border-radius:8px;background:#f8fafc;"></div>
                        <label>Назва</label>
                        <input type="text" id="modal-title" style="padding:10px;border:2px solid #e5e7eb;border-radius:8px;">
                        <label>Відео URL</label>
                        <input type="url" id="modal-video" style="padding:10px;border:2px solid #e5e7eb;border-radius:8px;">
                        <label>Текст</label>
                        <textarea id="modal-content" rows="8" style="width:100%;padding:10px;border:2px solid #e5e7eb;border-radius:8px;"></textarea>
                    </div>
                </div>
                <div style="padding:12px 20px;border-top:1px solid #e2e8f0;display:flex;gap:8px;justify-content:flex-end;">
                    <button onclick="closeLessonModal()" style="padding:10px 16px;background:#e2e8f0;border:none;border-radius:8px;color:#0f172a;cursor:pointer;">Скасувати</button>
                    <button onclick="saveLessonModal()" style="padding:10px 16px;background:#667eea;border:none;border-radius:8px;color:#fff;cursor:pointer;">Зберегти</button>
                </div>
            </div>
        </div>
        
        <!-- Modal: Manage User -->
        <div id="user-modal" style="position:fixed;inset:0;background:rgba(15,23,42,.5);display:none;align-items:center;justify-content:center;padding:16px;z-index:50;">
            <div style="background:white;width:100%;max-width:640px;border-radius:12px;box-shadow:0 20px 60px rgba(0,0,0,.25);overflow:hidden;">
                <div style="padding:16px 20px;border-bottom:1px solid #e2e8f0;display:flex;align-items:center;justify-content:space-between;">
                    <h3 style="margin:0;color:#0f172a;font-size:18px;">Керування користувачем: <span id="user-phone"></span></h3>
                    <button onclick="closeUserModal()" style="background:transparent;border:none;font-size:20px;color:#64748b;cursor:pointer;">×</button>
                </div>
                <div style="padding:16px 20px;">
                    <div style="display:grid;grid-template-columns:140px 1fr;gap:12px;align-items:center;margin-bottom:10px;">
                        <label>Доступ</label>
                        <div>
                            <label style="margin-right:12px;"><input type="checkbox" id="user-back"> Спина</label>
                            <label><input type="checkbox" id="user-neck"> Шия</label>
                        </div>
                        <label>День курсу</label>
                        <input type="number" id="user-day" min="0" max="21" style="padding:10px;border:2px solid #e5e7eb;border-radius:8px;">
                        <label>Теги</label>
                        <input type="text" id="user-tags" placeholder="#follow_up, #курс_спина" style="padding:10px;border:2px solid #e5e7eb;border-radius:8px;">
                    </div>
                </div>
                <div style="padding:12px 20px;border-top:1px solid #e2e8f0;display:flex;gap:8px;justify-content:flex-end;">
                    <button onclick="closeUserModal()" style="padding:10px 16px;background:#e2e8f0;border:none;border-radius:8px;color:#0f172a;cursor:pointer;">Скасувати</button>
                    <button onclick="saveUserModal()" style="padding:10px 16px;background:#667eea;border:none;border-radius:8px;color:#fff;cursor:pointer;">Зберегти</button>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        function showTab(tab) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            event.target.classList.add('active');
            document.getElementById(tab + '-tab').classList.add('active');
        }
        
        async function loadData() {
            const usersRes = await fetch('/admin/api/users');
            const users = await usersRes.json();
            
            const paymentsRes = await fetch('/admin/api/payments');
            const payments = await paymentsRes.json();
            
            const usersWithAccessRes = await fetch('/admin/api/users-with-access');
            const usersWithAccess = await usersWithAccessRes.json();
            
            const backRes = await fetch('/admin/api/lessons?course=back');
            const back = await backRes.json();
            const neckRes = await fetch('/admin/api/lessons?course=neck');
            const neck = await neckRes.json();
            
            // Stats
            document.getElementById('total-users').textContent = users.length;
            document.getElementById('total-leads').textContent = users.filter(u => u.status === 'lead').length;
            document.getElementById('total-paid').textContent = users.filter(u => u.status === 'paid' || u.status === 'active').length;
            document.getElementById('total-revenue').textContent = '$' + payments.reduce((sum, p) => sum + p.amount, 0).toFixed(2);
            
            // Users table
            const usersTable = document.getElementById('users-table');
            if (users.length === 0) {
                usersTable.innerHTML = '<tr><td colspan="12"><div class="empty-state">Немає користувачів</div></td></tr>';
            } else {
                usersTable.innerHTML = users.map(u => `
                    <tr>
                        <td>${u.phone}</td>
                        <td>${u.name || '-'}</td>
                        <td>${u.email || '-'}</td>
                        <td>${u.problem_area === 'back' ? 'Спина' : u.problem_area === 'neck' ? 'Шия' : u.problem_area || '-'}</td>
                        <td><span class="status ${u.status}">${u.status === 'lead' ? 'Лід' : u.status === 'paid' ? 'Оплачено' : u.status === 'active' ? 'Активний' : u.status}</span></td>
                        <td>${u.course_day || 0}</td>
                        <td>${(u.has_back_access ? 'Спина ' : '') + (u.has_neck_access ? 'Шия' : '') || '-'}</td>
                        <td>${[u.utm_source,u.utm_medium,u.utm_campaign].filter(Boolean).join(' / ') || '-'}</td>
                        <td>${new Date(u.registration_date).toLocaleDateString('uk-UA')}</td>
                        <td>${u.last_interaction ? new Date(u.last_interaction).toLocaleDateString('uk-UA') : '-'}</td>
                        <td>${u.tags || '-'}</td>
                        <td style="text-align:right;"><button class="tab" onclick="openUserModal('${u.phone}', '${(u.tags||'').replace(/'/g, \"\\'\")}', ${u.has_back_access?1:0}, ${u.has_neck_access?1:0}, ${u.course_day||0})">Керувати</button></td>
                    </tr>
                `).join('');
            }
            
            // Payments table
            const paymentsTable = document.getElementById('payments-table');
            if (payments.length === 0) {
                paymentsTable.innerHTML = '<tr><td colspan="6"><div class="empty-state">Немає платежів</div></td></tr>';
            } else {
                paymentsTable.innerHTML = payments.map(p => `
                    <tr>
                        <td>${p.id}</td>
                        <td>${p.phone}</td>
                        <td>$${p.amount.toFixed(2)}</td>
                        <td>${p.course === 'back' ? 'Спина' : p.course === 'neck' ? 'Шия' : p.course || '-'}</td>
                        <td><span class="status ${p.status}">${p.status === 'completed' ? 'Завершено' : p.status}</span></td>
                        <td>${new Date(p.payment_date).toLocaleDateString('uk-UA')}</td>
                    </tr>
                `).join('');
            }
            
            // Users with access table
            const accessTable = document.getElementById('users-with-access-table');
            if (usersWithAccess.length === 0) {
                accessTable.innerHTML = '<tr><td colspan="9"><div class="empty-state">Немає користувачів з доступами</div></td></tr>';
            } else {
                accessTable.innerHTML = usersWithAccess.map(u => {
                    const courses = [];
                    if (u.has_back_access) {
                        const source = u.back_access_source === 'paid' ? '💰 Оплачений' : '👤 Наданий адміном';
                        courses.push(`🔹 Спина (${source})`);
                    }
                    if (u.has_neck_access) {
                        const source = u.neck_access_source === 'paid' ? '💰 Оплачений' : '👤 Наданий адміном';
                        courses.push(`🔸 Шия (${source})`);
                    }
                    
                    let actions = '<div style="display:flex;gap:8px;justify-content:flex-end;">';
                    if (u.has_back_access && u.back_access_source === 'admin') {
                        actions += `<button onclick="revokeAccess('${u.phone}', 'back')" style="padding:6px 12px;background:#ef4444;color:white;border:none;border-radius:6px;cursor:pointer;font-size:13px;">❌ Спина</button>`;
                    }
                    if (u.has_neck_access && u.neck_access_source === 'admin') {
                        actions += `<button onclick="revokeAccess('${u.phone}', 'neck')" style="padding:6px 12px;background:#ef4444;color:white;border:none;border-radius:6px;cursor:pointer;font-size:13px;">❌ Шия</button>`;
                    }
                    if (actions === '<div style="display:flex;gap:8px;justify-content:flex-end;">') {
                        actions = '<span style="color:#64748b;font-size:13px;">-</span>';
                    }
                    actions += '</div>';
                    
                    return `
                        <tr>
                            <td>${u.phone}</td>
                            <td>${u.name}</td>
                            <td>${u.email}</td>
                            <td>${courses.join('<br>')}</td>
                            <td>${u.course_day_back || 0}/21</td>
                            <td>${u.course_day_neck || 0}/14</td>
                            <td><span class="status ${u.status}">${u.status === 'lead' ? 'Лід' : u.status === 'paid' ? 'Оплачено' : u.status === 'active' ? 'Активний' : u.status}</span></td>
                            <td>${new Date(u.registration_date).toLocaleDateString('uk-UA')}</td>
                            <td style="text-align:right;">${actions}</td>
                        </tr>
                    `;
                }).join('');
            }

            // Back lessons
            const backTable = document.getElementById('back-lessons');
            if (Array.isArray(back) && back.length > 0) {
                backTable.innerHTML = back.map(l => `
                    <tr>
                        <td>${l.day}</td>
                        <td>${l.title || '-'}</td>
                        <td><a href="${l.video_url || '#'}" target="_blank">${l.video_url ? 'Переглянути' : '-'}</a></td>
                        <td>${(l.content || '').slice(0,80)}${(l.content||'').length>80?'…':''}</td>
                        <td style="text-align:right;">
                            <button class="tab" onclick="openLessonModal('back', ${l.id}, ${l.day}, '${(l.title||'').replace(/'/g,\"\\'\")}', '${(l.video_url||'').replace(/'/g,\"\\'\")}', \`${(l.content||'').replace(/`/g,'\\`')}\`)">Редагувати</button>
                        </td>
                    </tr>
                `).join('');
            } else {
                backTable.innerHTML = '<tr><td colspan="5"><div class="empty-state">Уроків немає</div></td></tr>';
            }

            // Neck lessons
            const neckTable = document.getElementById('neck-lessons');
            if (Array.isArray(neck) && neck.length > 0) {
                neckTable.innerHTML = neck.map(l => `
                    <tr>
                        <td>${l.day}</td>
                        <td>${l.title || '-'}</td>
                        <td><a href="${l.video_url || '#'}" target="_blank">${l.video_url ? 'Переглянути' : '-'}</a></td>
                        <td>${(l.content || '').slice(0,80)}${(l.content||'').length>80?'…':''}</td>
                        <td style="text-align:right;">
                            <button class="tab" onclick="openLessonModal('neck', ${l.id}, ${l.day}, '${(l.title||'').replace(/'/g,\"\\'\")}', '${(l.video_url||'').replace(/'/g,\"\\'\")}', \`${(l.content||'').replace(/`/g,'\\`')}\`)">Редагувати</button>
                        </td>
                    </tr>
                `).join('');
            } else {
                neckTable.innerHTML = '<tr><td colspan="5"><div class="empty-state">Уроків немає</div></td></tr>';
            }
            
            // Load statistics
            loadStatistics(users, payments);
            
            // Load messages
            loadMessages();
            
            // Load logs
            loadLogs();
            
            // Load audit log
            loadAuditLog();
        }
        
        async function loadStatistics(users, payments) {
            // Funnel conversion
            const longFunnel = users.filter(u => u.funnel_type === 'long').length;
            const shortFunnel = users.filter(u => u.funnel_type === 'short').length;
            document.getElementById('long-funnel').textContent = longFunnel;
            document.getElementById('short-funnel').textContent = shortFunnel;
            
            // Activity stats
            const activeUsers = users.filter(u => u.status === 'active' || u.status === 'paid').length;
            const lastWeek = new Date();
            lastWeek.setDate(lastWeek.getDate() - 7);
            const recentUsers = users.filter(u => new Date(u.last_interaction) > lastWeek).length;
            
            document.getElementById('activity-stats').innerHTML = `
                <div>Активних користувачів: <strong>${activeUsers}</strong></div>
                <div>Активних за останній тиждень: <strong>${recentUsers}</strong></div>
            `;
        }
        
        async function loadMessages() {
            try {
                const res = await fetch('/admin/api/bot-messages');
                const messages = await res.json();
                const table = document.getElementById('messages-table');
                
                if (messages.length === 0) {
                    table.innerHTML = '<tr><td colspan="5"><div class="empty-state">Немає повідомлень</div></td></tr>';
                } else {
                    table.innerHTML = messages.map(m => `
                        <tr>
                            <td><code>${m.key}</code></td>
                            <td>${(m.text_ua || '').slice(0, 100)}${(m.text_ua || '').length > 100 ? '...' : ''}</td>
                            <td>${(m.text_es || '').slice(0, 100)}${(m.text_es || '').length > 100 ? '...' : ''}</td>
                            <td>${m.updated_at ? new Date(m.updated_at).toLocaleDateString('uk-UA') : '-'}</td>
                            <td style="text-align:right;"><button class="tab" onclick="openMessageModal('${m.key}', '${(m.text_ua||'').replace(/'/g,\"\\'\")}', '${(m.text_es||'').replace(/'/g,\"\\'\")}')">Редагувати</button></td>
                        </tr>
                    `).join('');
                }
            } catch (error) {
                console.error('Error loading messages:', error);
            }
        }
        
        async function loadLogs() {
            try {
                const res = await fetch('/admin/api/logs?limit=100');
                const logs = await res.json();
                const table = document.getElementById('logs-table');
                
                if (logs.length === 0) {
                    table.innerHTML = '<tr><td colspan="4"><div class="empty-state">Немає логів</div></td></tr>';
                } else {
                    table.innerHTML = logs.map(log => `
                        <tr>
                            <td>${new Date(log.timestamp).toLocaleString('uk-UA')}</td>
                            <td><span class="status ${log.level.toLowerCase()}">${log.level}</span></td>
                            <td>${log.module || '-'}</td>
                            <td>${log.message}</td>
                        </tr>
                    `).join('');
                }
            } catch (error) {
                console.error('Error loading logs:', error);
            }
        }
        
        async function loadAuditLog() {
            try {
                const res = await fetch('/admin/api/audit-log?limit=100');
                const auditLogs = await res.json();
                const table = document.getElementById('audit-table');
                
                if (auditLogs.length === 0) {
                    table.innerHTML = '<tr><td colspan="7"><div class="empty-state">Немає записів</div></td></tr>';
                } else {
                    table.innerHTML = auditLogs.map(log => `
                        <tr>
                            <td>${new Date(log.created_at).toLocaleString('uk-UA')}</td>
                            <td>${log.table_name}</td>
                            <td>${log.record_id || '-'}</td>
                            <td>${log.action}</td>
                            <td>${log.changed_by || '-'}</td>
                            <td>${log.old_values ? JSON.stringify(log.old_values).slice(0, 100) + '...' : '-'}</td>
                            <td>${log.new_values ? JSON.stringify(log.new_values).slice(0, 100) + '...' : '-'}</td>
                        </tr>
                    `).join('');
                }
            } catch (error) {
                console.error('Error loading audit log:', error);
            }
        }
        
        async function exportUsers(format) {
            window.location.href = `/admin/api/export/users?format=${format}`;
        }
        window.exportUsers = exportUsers;
        
        async function exportPayments(format) {
            window.location.href = `/admin/api/export/payments?format=${format}`;
        }
        window.exportPayments = exportPayments;
        
        loadData();
        setInterval(loadData, 30000);
        
        // Grant Access Form
        document.getElementById('grant-access-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const phone = document.getElementById('grant-phone').value.trim();
            const course = document.getElementById('grant-course').value;
            const resultDiv = document.getElementById('grant-result');
            
            if (!phone || !course) {
                resultDiv.style.display = 'block';
                resultDiv.style.background = '#fee2e2';
                resultDiv.style.color = '#991b1b';
                resultDiv.textContent = 'Будь ласка, заповніть всі поля';
                return;
            }
            
            try {
                const response = await fetch('/admin/api/grant-access', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({phone, course})
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    resultDiv.style.display = 'block';
                    resultDiv.style.background = '#d1fae5';
                    resultDiv.style.color = '#065f46';
                    resultDiv.textContent = '✅ Доступ успішно надано! Користувачу відправлено повідомлення.';
                    document.getElementById('grant-phone').value = '';
                    document.getElementById('grant-course').value = '';
                    await loadData();
                } else {
                    throw new Error(data.error || 'Unknown error');
                }
            } catch (error) {
                resultDiv.style.display = 'block';
                resultDiv.style.background = '#fee2e2';
                resultDiv.style.color = '#991b1b';
                resultDiv.textContent = '❌ Помилка: ' + error.message;
            }
            
            // Перезавантажуємо дані після надання доступу
            await loadData();
        });

        // User modal
        function openUserModal(phone, tags, back, neck, day){
            document.getElementById('user-phone').textContent = phone;
            document.getElementById('user-tags').value = tags || '';
            document.getElementById('user-back').checked = !!back;
            document.getElementById('user-neck').checked = !!neck;
            document.getElementById('user-day').value = day || 0;
            document.getElementById('user-modal').style.display = 'flex';
        }
        window.openUserModal = openUserModal;

        function closeUserModal(){
            document.getElementById('user-modal').style.display = 'none';
        }
        window.closeUserModal = closeUserModal;

        async function saveUserModal(){
            const phone = document.getElementById('user-phone').textContent;
            const payload = {
                tags: document.getElementById('user-tags').value,
                has_back_access: document.getElementById('user-back').checked ? 1 : 0,
                has_neck_access: document.getElementById('user-neck').checked ? 1 : 0,
                course_day: parseInt(document.getElementById('user-day').value, 10) || 0
            };
            await fetch(`/admin/api/users/${phone}`, { method:'PUT', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
            closeUserModal();
            await loadData();
        }
        window.saveUserModal = saveUserModal;

        // Модальне редагування
        function openLessonModal(course, id, day, title, video, content){
            document.getElementById('modal-course').value = course;
            document.getElementById('modal-lesson-id').value = id;
            document.getElementById('modal-day-text').textContent = day;
            document.getElementById('modal-title').value = title || '';
            document.getElementById('modal-video').value = video || '';
            document.getElementById('modal-content').value = content || '';
            document.getElementById('lesson-modal').style.display = 'flex';
        }
        window.openLessonModal = openLessonModal;

        function closeLessonModal(){
            document.getElementById('lesson-modal').style.display = 'none';
        }
        window.closeLessonModal = closeLessonModal;

        async function saveLessonModal(){
            const id = document.getElementById('modal-lesson-id').value;
            const payload = {
                title: document.getElementById('modal-title').value,
                video_url: document.getElementById('modal-video').value,
                content: document.getElementById('modal-content').value
            };
            await fetch(`/admin/api/lessons/${id}`, { method:'PUT', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
            closeLessonModal();
            await loadData();
        }
        window.saveLessonModal = saveLessonModal;
        
        // Revoke access function
        async function revokeAccess(phone, course) {
            if (!confirm(`Ви впевнені, що хочете забрати доступ до курсу "${course === 'back' ? 'Спина' : 'Шия'}" у користувача ${phone}?`)) {
                return;
            }
            
            try {
                const response = await fetch('/admin/api/revoke-access', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ phone, course })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    await loadData();
                    alert('✅ Доступ успішно забрано');
                } else {
                    alert('❌ Помилка: ' + (data.error || 'Невідома помилка'));
                }
            } catch (error) {
                alert('❌ Помилка: ' + error.message);
            }
        }
        window.revokeAccess = revokeAccess;
        
        // Health check functions
        async function checkHealth() {
            const modal = document.getElementById('health-modal');
            const content = document.getElementById('health-content');
            modal.style.display = 'flex';
            
            content.innerHTML = `
                <div style="text-align:center;padding:20px;">
                    <div class="loader" style="border:3px solid #f3f4f6;border-top:3px solid #667eea;border-radius:50%;width:40px;height:40px;animation:spin 1s linear infinite;margin:0 auto;"></div>
                    <p style="margin-top:16px;color:#64748b;">Checking system health...</p>
                </div>
            `;
            
            try {
                const response = await fetch('/health');
                const data = await response.json();
                
                const statusColor = data.status === 'healthy' ? '#10b981' : '#ef4444';
                const statusIcon = data.status === 'healthy' ? '✅' : '❌';
                
                let checksHtml = '';
                if (data.checks) {
                    checksHtml = Object.entries(data.checks).map(([key, value]) => {
                        const checkStatus = value.status === 'ok' ? '✅' : '❌';
                        const checkColor = value.status === 'ok' ? '#10b981' : '#ef4444';
                        return `
                            <div style="display:flex;justify-content:space-between;align-items:center;padding:12px;background:#f8fafc;border-radius:8px;margin-bottom:8px;">
                                <span style="font-weight:500;color:#334155;">${key.charAt(0).toUpperCase() + key.slice(1).replace('_', ' ')}</span>
                                <span style="color:${checkColor};font-weight:600;">${checkStatus} ${value.status === 'ok' ? 'OK' : 'ERROR'}</span>
                            </div>
                        `;
                    }).join('');
                }
                
                content.innerHTML = `
                    <div style="padding:10px;">
                        <div style="text-align:center;padding:16px;background:${statusColor}15;border-radius:8px;margin-bottom:20px;">
                            <div style="font-size:32px;margin-bottom:8px;">${statusIcon}</div>
                            <div style="font-size:18px;font-weight:600;color:${statusColor};margin-bottom:4px;">${data.status.toUpperCase()}</div>
                            <div style="font-size:14px;color:#64748b;">System is ${data.status === 'healthy' ? 'operational' : 'unhealthy'}</div>
                        </div>
                        <div>
                            <h4 style="margin-bottom:12px;color:#0f172a;">Checks:</h4>
                            ${checksHtml}
                        </div>
                    </div>
                `;
            } catch (error) {
                content.innerHTML = `
                    <div style="text-align:center;padding:20px;">
                        <div style="font-size:32px;margin-bottom:8px;">❌</div>
                        <div style="color:#ef4444;font-weight:600;margin-bottom:8px;">Connection Error</div>
                        <div style="color:#64748b;font-size:14px;">${error.message}</div>
                    </div>
                `;
            }
        }
        window.checkHealth = checkHealth;
        
        function closeHealthModal() {
            document.getElementById('health-modal').style.display = 'none';
        }
        window.closeHealthModal = closeHealthModal;
    </script>
</body>
</html>
'''

