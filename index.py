from http.server import BaseHTTPRequestHandler
import json
import urllib.parse

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data.decode('utf-8'))

        processed_students = []

        TEMPLATE_SUBMITTED = "Hi *{name}*, thank you for submitting your details for *{school}*. We have successfully received your information!"
        TEMPLATE_PENDING = "Hi *{name}*, we noticed you haven't submitted your details yet for *{school}*. Please share it as soon as possible."

        for student in data.get('students', []):
            name = student.get('name', '').strip()
            school = student.get('school', '').strip()
            phone = str(student.get('phone', '')).strip().replace(" ", "").replace("-", "")
            status = student.get('status', '').strip().lower()

            if len(phone) == 10 and not phone.startswith('+'):
                phone = "91" + phone
            elif phone.startswith('+'):
                  phone = phone.replace("+", "")

            if status == "submitted":
                message = TEMPLATE_SUBMITTED.format(name=name, school=school)
                btn_color = "btn-success"
            else:
                message = TEMPLATE_PENDING.format(name=name, school=school)
                btn_color = "btn-warning"

            encoded_message = urllib.parse.quote(message)
            wa_link = f"https://api.whatsapp.com/send?phone={phone}&text={encoded_message}"

            processed_students.append({
                "name": name,
                "school": school,
                "phone": phone,
                "status": status.capitalize(),
                "link": wa_link,
                "btn_class": btn_color
            })

        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({"students": processed_students}).encode('utf-8'))
        return