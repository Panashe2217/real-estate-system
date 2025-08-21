# Read the file
with open('app/templates/user_dashboard.html', 'r') as f:
    content = f.read()

# Fix the endpoints
content = content.replace("url_for('inquire',", "url_for('main.inquire',")
content = content.replace("url_for('review',", "url_for('main.review',")

# Write back
with open('app/templates/user_dashboard.html', 'w') as f:
    f.write(content)

print('Fixed inquire and review endpoints in user_dashboard.html')