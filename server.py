import os
import threading
import time
from flask import Flask, render_template, request

app = Flask(__name__)
may = {}                      # du lieu moi nhat cua tung may
khoa = threading.Lock()
TRUONG = ('ip', 'giot_phut', 'ml_gio', 'con_lai_ml', 'phut_con', 'trang_thai')


@app.route('/')
def home():
    return render_template('wed.html')


@app.route('/api/ping')
def ping():
    return {'ok': True}


@app.route('/api/data', methods=['POST'])
def nhan_du_lieu():
    d = request.get_json(silent=True)
    if not isinstance(d, dict) or not isinstance(d.get('ma_may'), str):
        return {'ok': False}, 400
    ma = d['ma_may'].strip().upper()[:16]
    with khoa:
        if ma not in may and len(may) >= 50:
            return {'ok': False}, 429
        may[ma] = {k: d.get(k) for k in TRUONG} | {'luc': time.time()}
    return {'ok': True}


@app.route('/api/data')
def gui_du_lieu():
    now = time.time()
    with khoa:
        return {m: v | {'tre': round(now - v['luc'])} for m, v in may.items()}


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
    