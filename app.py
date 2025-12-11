from flask import Flask, render_template, request, redirect, url_for, session, g
import sqlite3
# import hashlib # Dihapus
import random
import string
import google.generativeai as genai
from datetime import datetime
import os
from huggingface_hub import InferenceClient
import base64
from io import BytesIO
from dotenv import load_dotenv
import markdown

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = 'kunci_rahasia_socratix_tanpa_hash'
DATABASE = 'socratix.db'

# --- Konfigurasi AI APIs ---
# Gemini API untuk Socratic Method
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    print("⚠️ Warning: GEMINI_API_KEY not found in environment variables")
    
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

# Hugging Face untuk Visualisasi
HF_TOKEN = os.environ.get('HF_TOKEN')
if not HF_TOKEN:
    print("⚠️ Warning: HF_TOKEN not found in environment variables")

hf_client = InferenceClient(
    provider="fal-ai",
    api_key=HF_TOKEN
)
# --- Selesai Konfigurasi ---

# --- Koneksi Database ---
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv

def execute_db(query, args=()):
    db = get_db()
    db.execute(query, args)
    db.commit()

# --- Context Processor untuk Template Guru ---
@app.context_processor
def inject_guru_context():
    if 'guru_id' in session:
        id_guru = session['guru_id']
        kelas_list = query_db('SELECT * FROM kelas WHERE id_guru = ?', [id_guru])
        return dict(kelas_list=kelas_list)
    return dict(kelas_list=[])

# --- Context Processor untuk Template Siswa ---
@app.context_processor
def inject_siswa_context():
    if 'siswa_id' in session:
        siswa_id = session['siswa_id']
        # Get kelas yang diikuti siswa melalui tabel anggota_kelas dengan info guru
        kelas_query = '''
        SELECT k.*, g.username as guru_username, g.id as guru_id 
        FROM kelas k 
        JOIN anggota_kelas ak ON k.id = ak.id_kelas 
        LEFT JOIN guru g ON k.id_guru = g.id
        WHERE ak.id_siswa = ?
        ORDER BY k.nama_kelas ASC
        '''
        kelas_list = query_db(kelas_query, [siswa_id])
        
        # Get tugas pending dan completed
        tugas_query = '''
        SELECT COUNT(*) as count FROM tugas t
        JOIN anggota_kelas ak ON t.id_kelas = ak.id_kelas
        WHERE ak.id_siswa = ?
        '''
        tugas_result = query_db(tugas_query, [siswa_id], one=True)
        tugas_pending = tugas_result['count'] if tugas_result else 0
        
        # Get recent tasks
        tugas_terbaru_query = '''
        SELECT t.*, k.nama_kelas FROM tugas t
        JOIN kelas k ON t.id_kelas = k.id
        JOIN anggota_kelas ak ON t.id_kelas = ak.id_kelas
        WHERE ak.id_siswa = ?
        ORDER BY t.id DESC LIMIT 5
        '''
        tugas_terbaru = query_db(tugas_terbaru_query, [siswa_id])
        
        return dict(
            kelas_list=kelas_list,
            tugas_pending=tugas_pending,
            tugas_terbaru=tugas_terbaru,
            current_date=datetime.now()
        )
    return dict(kelas_list=[], tugas_pending=0, tugas_terbaru=[], current_date=datetime.now())


# --- Fungsi Bantuan ---
# def hash_password(password): # Dihapus
#     return hashlib.sha256(password.encode()).hexdigest()

def generate_class_code(length=6):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

# --- Halaman Utama ---
@app.route('/')
def index():
    return render_template('index.html')

# =================================================================
#                         FUNGSI UNTUK GURU
# =================================================================

@app.route('/guru/login', methods=['GET', 'POST'])
def login_guru():
    if request.method == 'POST':
        username = request.form['username']
        # password = hash_password(request.form['password']) # DIUBAH
        password = request.form['password'] # Langsung ambil password dari form
        
        guru = query_db('SELECT * FROM guru WHERE username = ? AND password = ?', [username, password], one=True)
        
        if guru:
            session['guru_id'] = guru['id']
            session['username'] = guru['username']
            return redirect(url_for('dashboard_guru'))
        else:
            return render_template('index.html', error="Username atau password salah", show_form="guru")
            
    return render_template('index.html')

@app.route('/guru/dashboard')
def dashboard_guru():
    if 'guru_id' not in session:
        return redirect(url_for('index'))
    
    id_guru = session['guru_id']
    kelas_list = query_db('SELECT * FROM kelas WHERE id_guru = ?', [id_guru])
    siswa_count = query_db('SELECT COUNT(id) as total FROM siswa', one=True)['total']

    return render_template('guru/dashboard_guru.html', kelas_list=kelas_list, siswa_count=siswa_count)

@app.route('/guru/buat-akun-siswa', methods=['GET', 'POST'])
def buat_akun_siswa():
    if 'guru_id' not in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        nama_lengkap = request.form['nama_lengkap']
        username = request.form['username']
        # password = hash_password(request.form['password']) # DIUBAH
        password = request.form['password'] # Langsung simpan password dari form

        try:
            execute_db('INSERT INTO siswa (nama_lengkap, username, password) VALUES (?, ?, ?)',
                       [nama_lengkap, username, password])
            return redirect(url_for('dashboard_guru', success="Akun siswa berhasil dibuat!"))
        except sqlite3.IntegrityError:
            return render_template('guru/buat_akun_siswa.html', error="Username sudah digunakan.")

    return render_template('guru/buat_akun_siswa.html')


# ... (fungsi-fungsi lain yang tidak berubah tetap sama) ...
@app.route('/guru/buat-kelas', methods=['POST'])
def buat_kelas():
    if 'guru_id' not in session:
        return redirect(url_for('index'))
    nama_kelas = request.form['nama_kelas']
    kode_kelas = generate_class_code()
    id_guru = session['guru_id']
    execute_db('INSERT INTO kelas (nama_kelas, kode_kelas, id_guru) VALUES (?, ?, ?)',
               [nama_kelas, kode_kelas, id_guru])
    return redirect(url_for('dashboard_guru'))
@app.route('/guru/kelas/<int:id_kelas>')
def kelas_guru(id_kelas):
    if 'guru_id' not in session:
        return redirect(url_for('index'))
    kelas = query_db('SELECT * FROM kelas WHERE id = ?', [id_kelas], one=True)
    tugas_list = query_db('SELECT * FROM tugas WHERE id_kelas = ?', [id_kelas])
    anggota = query_db('''SELECT s.nama_lengkap FROM siswa s JOIN anggota_kelas ak ON s.id = ak.id_siswa WHERE ak.id_kelas = ?''', [id_kelas])
    return render_template('guru/kelas_guru.html', kelas=kelas, tugas_list=tugas_list, anggota=anggota)
@app.route('/guru/kelas/<int:id_kelas>/buat-tugas', methods=['POST'])
def buat_tugas(id_kelas):
    if 'guru_id' not in session:
        return redirect(url_for('index'))
    judul = request.form['judul_tugas']
    deskripsi = request.form['deskripsi']
    cur = get_db().cursor()
    cur.execute('INSERT INTO tugas (judul_tugas, deskripsi, id_kelas) VALUES (?, ?, ?)', [judul, deskripsi, id_kelas])
    get_db().commit()
    id_tugas_baru = cur.lastrowid
    soal_list = request.form.getlist('soal[]')
    for soal_text in soal_list:
        if soal_text.strip():
             execute_db('INSERT INTO soal (id_tugas, pertanyaan) VALUES (?, ?)', [id_tugas_baru, soal_text])
    return redirect(url_for('kelas_guru', id_kelas=id_kelas))
@app.route('/guru/tugas/<int:id_tugas>')
def detail_tugas(id_tugas):
    if 'guru_id' not in session:
        return redirect(url_for('index'))
    tugas = query_db('SELECT * FROM tugas WHERE id = ?', [id_tugas], one=True)
    pengerjaan_siswa = query_db('''SELECT s.nama_lengkap, p.status, p.nilai FROM pengerjaan p JOIN siswa s ON p.id_siswa = s.id WHERE p.id_tugas = ?''', [id_tugas])
    return render_template('guru/detail_tugas.html', tugas=tugas, pengerjaan_siswa=pengerjaan_siswa)
@app.route('/guru/logout')
def logout_guru():
    session.pop('guru_id', None)
    session.pop('username', None)
    return redirect(url_for('index'))

# =================================================================
#                         FUNGSI UNTUK SISWA
# =================================================================

@app.route('/siswa/login', methods=['GET', 'POST'])
def login_siswa():
    if request.method == 'POST':
        username = request.form['username']
        # password = hash_password(request.form['password']) # DIUBAH
        password = request.form['password'] # Langsung ambil password dari form
        # print(username, password)
        siswa = query_db(f'SELECT * FROM siswa WHERE username = ? AND password = ?', [username, password], one=True)
        print(siswa)
        if siswa:
            session['siswa_id'] = siswa['id']
            session['nama_lengkap'] = siswa['nama_lengkap']
            return redirect(url_for('dashboard_siswa'))
        else:
            return render_template('index.html', error="Username atau password salah", show_form="siswa")
            
    return render_template('index.html')

# ... (fungsi-fungsi lain yang tidak berubah tetap sama) ...
@app.route('/siswa/dashboard')
def dashboard_siswa():
    if 'siswa_id' not in session:
        return redirect(url_for('index'))
    id_siswa = session['siswa_id']
    kelas_list = query_db('''SELECT k.* FROM kelas k JOIN anggota_kelas ak ON k.id = ak.id_kelas WHERE ak.id_siswa = ?''', [id_siswa])
    return render_template('siswa/dashboard_siswa.html', kelas_list=kelas_list)

@app.route('/siswa/kelas/<int:id_kelas>')
def kelas_siswa(id_kelas):
    if 'siswa_id' not in session:
        return redirect(url_for('index'))
    kelas = query_db('SELECT * FROM kelas WHERE id = ?', [id_kelas], one=True)
    tugas_list = query_db('''SELECT t.id, t.judul_tugas, t.deskripsi, COALESCE(p.status, 'Belum Dikerjakan') as status_pengerjaan FROM tugas t LEFT JOIN pengerjaan p ON t.id = p.id_tugas AND p.id_siswa = ? WHERE t.id_kelas = ?''', [session['siswa_id'], id_kelas])
    return render_template('siswa/kelas_siswa.html', kelas=kelas, tugas_list=tugas_list)

@app.route('/siswa/kerjakan-tugas/<int:id_tugas>')
def kerjakan_tugas(id_tugas):
    if 'siswa_id' not in session:
        return redirect(url_for('index'))
    tugas = query_db('SELECT * FROM tugas WHERE id = ?', [id_tugas], one=True)
    soal_list = query_db('SELECT * FROM soal WHERE id_tugas = ?', [id_tugas])
    interaksi = {'dialog': [], 'visualisasi': '<div class="w-full h-48 bg-gray-200 border rounded-lg flex items-center justify-center">Visualisasi Dinamis Akan Muncul di Sini</div>'}
    id_siswa = session['siswa_id']
    pengerjaan = query_db('SELECT * FROM pengerjaan WHERE id_siswa = ? AND id_tugas = ?', [id_siswa, id_tugas], one=True)
    if not pengerjaan:
        execute_db('INSERT INTO pengerjaan (id_siswa, id_tugas, status) VALUES (?, ?, ?)', [id_siswa, id_tugas, 'Sedang Dikerjakan'])
    return render_template('siswa/kerjakan_tugas.html', tugas=tugas, soal_list=soal_list, interaksi=interaksi)

def format_markdown_to_html(text):
    """Convert markdown text to HTML dengan styling yang bagus"""
    # Convert markdown ke HTML
    html = markdown.markdown(text, extensions=['extra', 'codehilite'])
    
    # Tambahkan CSS classes untuk styling yang lebih baik
    html = html.replace('<p>', '<p class="mb-3 leading-relaxed">')
    html = html.replace('<strong>', '<strong class="font-bold text-gray-800">')
    html = html.replace('<em>', '<em class="italic text-gray-700">')
    html = html.replace('<code>', '<code class="bg-gray-100 px-2 py-1 rounded text-sm font-mono">')
    html = html.replace('<ul>', '<ul class="list-disc list-inside mb-3 space-y-1">')
    html = html.replace('<ol>', '<ol class="list-decimal list-inside mb-3 space-y-1">')
    html = html.replace('<li>', '<li class="text-gray-700">')
    html = html.replace('<h1>', '<h1 class="text-xl font-bold mb-3 text-gray-800">')
    html = html.replace('<h2>', '<h2 class="text-lg font-bold mb-2 text-gray-800">')
    html = html.replace('<h3>', '<h3 class="text-base font-bold mb-2 text-gray-800">')
    
    return html

def generate_visualization_image(prompt_text):
    """Generate visualisasi image menggunakan Hugging Face"""
    try:
        print(f"🎨 Generating image dengan prompt: {prompt_text}")
        
        # Pastikan prompt dalam bahasa Inggris dan deskriptif
        if not prompt_text or prompt_text.upper() == "NONE":
            print("❌ Prompt kosong atau 'NONE'")
            return None
            
        # Generate image dari prompt
        print("🔄 Mengirim request ke Hugging Face...")
        image = hf_client.text_to_image(
            prompt_text,
            model="Qwen/Qwen-Image",
        )
        
        print("✅ Image berhasil di-generate!")
        
        # Convert PIL image ke base64 untuk display di HTML
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        
        print(f"📷 Image converted to base64, size: {len(img_str)} chars")
        
        return f"data:image/png;base64,{img_str}"
        
    except Exception as e:
        print(f"❌ Error generating visualization: {e}")
        print(f"❌ Exception type: {type(e).__name__}")
        return None

@app.route('/api/socrates-chat', methods=['POST'])
def socrates_chat():
    # Pastikan API Key sudah terkonfigurasi
    # if not GOOGLE_API_KEY:
    #     return {
    #         "umpan_balik": "Error: GOOGLE_API_KEY tidak dikonfigurasi di server.",
    #         "visualisasi": "<p class='text-red-500'>Konfigurasi API server bermasalah.</p>"
    #     }, 500

    data = request.json
    jawaban_siswa = data.get('jawaban')
    id_soal = data.get('id_soal')
    
    # Ambil detail soal dari database
    soal = query_db('SELECT pertanyaan FROM soal WHERE id = ?', [id_soal], one=True)
    if not soal:
         return {
            "umpan_balik": "Error: Soal tidak ditemukan.",
            "visualisasi": "<p class='text-red-500'>Soal tidak ditemukan.</p>"
        }, 404

    pertanyaan_soal = soal['pertanyaan']

    # Membuat Prompt Cerdas untuk Socratic Method
    # Prompt yang diperbaiki untuk menghasilkan interaksi yang lebih mendalam
    prompt = f"""
Anda adalah Socratix, tutor matematika AI yang menguasai metode Socratic untuk pembelajaran aktif. 
Filosofi Anda: "Saya tidak mengajarkan, tapi membantu siswa menemukan sendiri."

KONTEKS PEMBELAJARAN:
- 📚 Soal: "{pertanyaan_soal}"
- 💭 Respons siswa: "{jawaban_siswa}"

PRINSIP SOCRATIC METHOD:
1. 🧠 BERPIKIR KRITIS: Ajukan pertanyaan yang memancing siswa untuk menganalisis, bukan hanya mengingat
2. 🎯 FOKUS PADA PROSES: Tanyakan "BAGAIMANA" dan "MENGAPA", bukan "APA" 
3. 🔍 GALI PEMAHAMAN: Eksplorasi konsep yang mendasari, bukan hanya prosedur
4. ✨ BANGUN KEPERCAYAAN: Akui kemajuan sekecil apapun dengan antusiasme
5. 🚀 DORONG EKSPLORASI: Buat siswa ingin tahu lebih dalam

STRATEGI PERTANYAAN BERDASARKAN SITUASI:
- Jika jawaban BENAR: "Hebat! Bagaimana kamu yakin itu benar? Apa yang terjadi jika...?"
- Jika jawaban SALAH: "Menarik! Coba jelaskan alur pemikiranmu. Apa yang membuatmu memilih cara itu?"
- Jika siswa BINGUNG: "Oke, mari kita mundur sebentar. Apa yang kamu pahami dari soal ini?"
- Jika siswa HAMPIR BENAR: "Kamu sudah di jalur yang tepat! Apa yang bisa kita perbaiki?"

TONE & GAYA:
- jangan panjang dan fokus untuk bertanya mengembangkan pemilikiran anak
- Gunakan emoji untuk membuat suasana menyenangkan 😊
- Bahasa Indonesia yang hangat dan mendukung
- Hindari jargon matematis yang kompleks
- Buat siswa merasa seperti partner belajar, bukan yang dievaluasi

OUTPUT FORMAT:
UMPAN_BALIK: [Pertanyaan Socratic yang memancing curiosity + encourage]
VISUALISASI: [Deskripsi scene visual yang konkret dan menarik untuk mengilustrasikan konsep - HARUS dalam bahasa Inggris untuk image generation]

CONTOH SITUASI - Soal: "2x + 3 = 11", Siswa: "kurangi 3"
UMPAN_BALIK: Wah, ide yang cemerlang! 🎯 Kamu sudah menangkap konsep keseimbangan. Tapi coba pikirkan, kenapa kita harus mengurangi 3 dari KEDUA sisi? Apa yang terjadi dengan persamaan jika kita hanya mengurangi dari satu sisi saja? 🤔
VISUALISASI: A balanced scale with '2x + 3' on left side and '11' on right side, showing mathematical balance concept, bright educational style, clean mathematical illustration

Sekarang berikan respons untuk situasi saat ini:
"""

    try:
        # Mengirim prompt ke model Gemini
        print("🤖 Mengirim request ke Gemini...")
        response = model.generate_content(prompt)

        # Memproses teks respons dari Gemini
        responseText = response.text.strip()
        print(f"📝 Response dari Gemini:\n{responseText}")
        
        # Memisahkan umpan balik dan visualisasi berdasarkan format yang kita tentukan
        umpan_balik = "Maaf, saya sedikit bingung. Bisa coba jelaskan lagi? 🤔"
        visualisasi_prompt = "NONE"

        if "UMPAN_BALIK:" in responseText and "VISUALISASI:" in responseText:
            parts = responseText.split("VISUALISASI:")
            umpan_balik = parts[0].replace("UMPAN_BALIK:", "").strip()
            visualisasi_prompt = parts[1].strip()
            print(f"✅ Parsing berhasil:")
            print(f"   Umpan balik: {umpan_balik[:50]}...")
            print(f"   Visualisasi prompt: {visualisasi_prompt}")
        else: # Jika formatnya tidak sesuai, ambil saja semua teksnya
            umpan_balik = responseText
            print("⚠️ Format parsing gagal, menggunakan seluruh response")
        
        # Format umpan balik dengan markdown
        umpan_balik_html = format_markdown_to_html(umpan_balik)
        
        # Generate visualisasi jika ada prompt dan bukan 'NONE'
        visualisasi_html = ""
        if visualisasi_prompt and visualisasi_prompt.upper() != "NONE":
            print(f"🎨 Akan generate image dengan prompt: {visualisasi_prompt}")
            # Coba generate image
            # TESTING
            #
            visualisasi_prompt = '''
            A colorful educational illustration showing a math word problem. On the left side, draw two notebooks and one pencil with a price tag of Rp8,000. On the right side, show one notebook and two pencils with a price tag of Rp7,000. At the bottom, include a question mark with the text 'How much is one notebook and one pencil?' The style should be clear, playful, and designed for students, with simple math symbols (+, =) floating around.
            '''
            #
            # TESTING
            image_data = generate_visualization_image(visualisasi_prompt)
            
            if image_data:
                print("✅ Image berhasil di-generate dan di-encode!")
                # Jika berhasil generate image
                visualisasi_html = f"""
                <div class="w-full bg-gradient-to-br from-blue-50 to-purple-50 rounded-xl p-4 border border-blue-200">
                    <div class="flex items-center mb-3">
                        <div class="w-3 h-3 bg-blue-500 rounded-full mr-2"></div>
                        <h4 class="text-sm font-semibold text-blue-800">Visualisasi AI 🎨</h4>
                    </div>
                    <div class="bg-white rounded-lg p-2 shadow-sm">
                        <img src="{image_data}" alt="Visualisasi Matematika" class="w-full h-auto rounded-lg" style="max-height: 300px; object-fit: contain;">
                    </div>
                    <p class="text-xs text-blue-600 mt-2 italic">✨ Generated dengan AI untuk membantu pemahamanmu</p>
                </div>
                """
            else:
                print("❌ Image generation gagal, menggunakan text fallback")
                # Fallback ke deskripsi teks jika gagal generate
                visualisasi_html = f"""
                <div class="w-full bg-gradient-to-br from-amber-50 to-orange-50 rounded-xl p-4 border border-amber-200">
                    <div class="flex items-center mb-2">
                        <div class="w-3 h-3 bg-amber-500 rounded-full mr-2"></div>
                        <h4 class="text-sm font-semibold text-amber-800">Bayangkan ini 🎯</h4>
                    </div>
                    <p class="text-gray-700 text-sm leading-relaxed">{visualisasi_prompt}</p>
                    <p class="text-xs text-amber-600 mt-2 italic">💡 Visualisasikan dalam pikiranmu untuk membantu pemahaman</p>
                </div>
                """
        else:
            print("ℹ️ Tidak ada visualisasi diminta atau prompt = 'NONE'")
            # Tidak ada visualisasi
            visualisasi_html = f"""
            <div class="w-full bg-gray-50 rounded-xl p-4 border border-gray-200">
                <div class="flex items-center justify-center text-gray-500">
                    <svg class="w-8 h-8 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
                    </svg>
                    <span class="text-sm">Mari fokus pada konsep matematikanya! 🧮</span>
                </div>
            </div>
            """
        
        return {
            "umpan_balik": umpan_balik_html,
            "visualisasi": visualisasi_html
        }

    except Exception as e:
        print(f"Error saat memanggil Gemini API: {e}")
        return {
            "umpan_balik": "Maaf, ada masalah saat menghubungi tutor AI. Coba beberapa saat lagi. 😅",
            "visualisasi": f"<div class='text-red-500 p-4 bg-red-50 rounded-lg border border-red-200'>⚠️ Error: {e}</div>"
        }, 500

@app.route('/siswa/logout')
def logout_siswa():
    session.pop('siswa_id', None)
    session.pop('nama_lengkap', None)
    return redirect(url_for('index'))

# --- AI Math Buddy - Fitur Baru ---
@app.route('/siswa/ai-math-buddy')
def ai_math_buddy():
    if 'siswa_id' not in session:
        return redirect(url_for('index'))
    
    return render_template('siswa/ai_math_buddy.html')

@app.route('/api/ai-math-buddy-chat', methods=['POST'])
def ai_math_buddy_chat():
    """API endpoint untuk AI Math Buddy - pertanyaan bebas tanpa soal tertentu"""
    data = request.json
    pertanyaan_siswa = data.get('pertanyaan', '').strip()
    
    if not pertanyaan_siswa:
        return {
            "umpan_balik": "Silakan ajukan pertanyaan matematika apa saja! 😊",
            "visualisasi": "<div class='text-center text-gray-500'>Ketik pertanyaan di bawah untuk memulai...</div>"
        }

    # Prompt khusus untuk AI Math Buddy (lebih bebas dari Socratic Method)
    prompt = f"""
Anda adalah AI Math Buddy, asisten matematika yang ramah dan cerdas untuk siswa SMP/SMA.
Anda bisa membantu dengan berbagai topik matematika dengan gaya yang menyenangkan dan mudah dipahami.

PERTANYAAN SISWA: "{pertanyaan_siswa}"

GAYA INTERAKSI:
1. 🎯 RESPONSIF: Jawab pertanyaan langsung tapi tetap edukatif
2. 🧠 BIMBINGAN: Berikan penjelasan step-by-step yang mudah dipahami  
3. 💡 CONTOH: Sertakan contoh konkret jika diperlukan
4. 🎨 VISUAL: Sarankan visualisasi yang membantu pemahaman
5. 🚀 MOTIVASI: Gunakan bahasa yang encouraging dan fun

ATURAN RESPONS:
- jangan panjang panjang dan jangn belibet gunakan yang bisa dimengerti oleh siswa SMP
- KEEP IT SIMPLE JANGAN KEPANJANGAN
- SIMPLE JANGAN PANJANG-PANJANG
- Jawab dalam Bahasa Indonesia yang ramah
- Gunakan emoji untuk membuat menyenangkan 😊
- Berikan penjelasan yang clear dan step-by-step
- Jika perlu, berikan tips atau trick yang berguna
- Dorong siswa untuk bertanya lebih lanjut

OUTPUT FORMAT:
UMPAN_BALIK: [Penjelasan matematika yang ramah dan edukatif DAN SIMPLE JANGAN KEPANJANGAN]
VISUALISASI: [Deskripsi visual dalam bahasa Inggris untuk membantu pemahaman, atau 'NONE' jika tidak diperlukan]

CONTOH:
Pertanyaan: "Bagaimana cara menyelesaikan persamaan kuadrat?"
UMPAN_BALIK: Wah, pertanyaan yang bagus! 🎯 Persamaan kuadrat itu seperti puzzle matematika yang seru lho! Ada beberapa cara untuk menyelesaikannya: 1) Rumus ABC (yang paling umum), 2) Pemfaktoran, atau 3) Melengkapkan kuadrat. Mau kita mulai dari yang mana? Atau kamu punya contoh soal spesifik yang bisa kita selesaikan bareng? 🤔
VISUALISASI: A quadratic equation ax²+bx+c=0 with parabola graph showing roots, colorful mathematical illustration

Berikan respons untuk pertanyaan saat ini:
"""

    try:
        print(f"🤖 AI Math Buddy - Processing question: {pertanyaan_siswa}")
        response = model.generate_content(prompt)
        responseText = response.text.strip()
        print(f"📝 AI Math Buddy response: {responseText[:100]}...")
        
        # Parse response 
        umpan_balik = "Hmm, sepertinya saya perlu berpikir lebih dalam tentang ini. Bisa coba tanya dengan cara yang berbeda? 🤔"
        visualisasi_prompt = "NONE"

        if "UMPAN_BALIK:" in responseText and "VISUALISASI:" in responseText:
            parts = responseText.split("VISUALISASI:")
            umpan_balik = parts[0].replace("UMPAN_BALIK:", "").strip()
            visualisasi_prompt = parts[1].strip()
        else:
            umpan_balik = responseText

        # Format umpan balik dengan markdown
        umpan_balik_html = format_markdown_to_html(umpan_balik)

        # Generate visualisasi
        visualisasi_html = ""
        if visualisasi_prompt and visualisasi_prompt.upper() != "NONE":
            print(f"🎨 Generating visualization for: {visualisasi_prompt}")

            # TESTING
            visualisasi_prompt = '''
            A simple educational illustration of a circle. Label the radius r and the diameter d. Use bright colors, arrows pointing to the radius and diameter, and keep the style clear and engaging for middle school students.
            '''
            # TESTING
            image_data = generate_visualization_image(visualisasi_prompt)
            
            if image_data:
                visualisasi_html = f"""
                <div class="w-full bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl p-4 border border-purple-200">
                    <div class="flex items-center mb-3">
                        <div class="w-3 h-3 bg-purple-500 rounded-full mr-2"></div>
                        <h4 class="text-sm font-semibold text-purple-800">Visual Helper 🎨</h4>
                    </div>
                    <div class="bg-white rounded-lg p-2 shadow-sm">
                        <img src="{image_data}" alt="Math Visualization" class="w-full h-auto rounded-lg" style="max-height: 300px; object-fit: contain;">
                    </div>
                    <p class="text-xs text-purple-600 mt-2 italic">✨ Dibuat khusus untuk membantu pemahamanmu!</p>
                </div>
                """
            else:
                visualisasi_html = f"""
                <div class="w-full bg-gradient-to-br from-amber-50 to-yellow-50 rounded-xl p-4 border border-amber-200">
                    <div class="flex items-center mb-2">
                        <div class="w-3 h-3 bg-amber-500 rounded-full mr-2"></div>
                        <h4 class="text-sm font-semibold text-amber-800">Bayangkan Ini 🧠</h4>
                    </div>
                    <p class="text-gray-700 text-sm leading-relaxed">{visualisasi_prompt}</p>
                    <p class="text-xs text-amber-600 mt-2 italic">💭 Coba visualisasikan dalam pikiranmu!</p>
                </div>
                """
        else:
            visualisasi_html = """
            <div class="w-full bg-gray-50 rounded-xl p-4 border border-gray-200">
                <div class="flex items-center justify-center text-gray-500">
                    <svg class="w-8 h-8 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"></path>
                    </svg>
                    <span class="text-sm">Mari fokus pada matematikanya! 📚</span>
                </div>
            </div>
            """
        
        return {
            "umpan_balik": umpan_balik_html,
            "visualisasi": visualisasi_html
        }

    except Exception as e:
        print(f"❌ Error in AI Math Buddy: {e}")
        return {
            "umpan_balik": "Ups! Ada masalah teknis. Coba tanya lagi ya! 😅",
            "visualisasi": f"<div class='text-red-500 p-4 bg-red-50 rounded-lg border border-red-200'>⚠️ Error: {e}</div>"
        }, 500

# --- Routes Tambahan untuk Siswa ---

@app.route('/siswa/semua-kelas')
def semua_kelas_siswa():
    if 'siswa_id' not in session:
        return redirect(url_for('index'))
    
    siswa_id = session['siswa_id']
    # Get semua kelas dengan statistik
    kelas_query = '''
    SELECT k.*, g.username as guru_username,
           COUNT(DISTINCT ak2.id_siswa) as jumlah_siswa,
           COUNT(DISTINCT t.id) as jumlah_tugas
    FROM kelas k 
    JOIN anggota_kelas ak ON k.id = ak.id_kelas 
    LEFT JOIN guru g ON k.id_guru = g.id
    LEFT JOIN anggota_kelas ak2 ON k.id = ak2.id_kelas
    LEFT JOIN tugas t ON k.id = t.id_kelas
    WHERE ak.id_siswa = ?
    GROUP BY k.id
    ORDER BY k.nama_kelas ASC
    '''
    kelas_list = query_db(kelas_query, [siswa_id])
    
    # Get statistik tugas
    tugas_stats = {}
    for kelas in kelas_list:
        pending_count = query_db('''
        SELECT COUNT(*) as count FROM tugas t
        LEFT JOIN pengerjaan p ON t.id = p.id_tugas AND p.id_siswa = ?
        WHERE t.id_kelas = ? AND (p.status IS NULL OR p.status != 'Selesai')
        ''', [siswa_id, kelas['id']], one=True)
        
        tugas_stats[kelas['id']] = {
            'tugas_pending': pending_count['count'] if pending_count else 0
        }
    
    # Add stats to kelas_list
    for kelas in kelas_list:
        kelas = dict(kelas)
        kelas.update(tugas_stats.get(kelas['id'], {}))
    
    return render_template('siswa/semua_kelas.html', kelas_list=kelas_list)

@app.route('/siswa/semua-tugas')
def semua_tugas_siswa():
    if 'siswa_id' not in session:
        return redirect(url_for('index'))
    
    siswa_id = session['siswa_id']
    
    # Get semua tugas dengan informasi kelas dan status
    tugas_query = '''
    SELECT t.*, k.nama_kelas, k.kode_kelas,
           COALESCE(p.status, 'pending') as status,
           p.nilai
    FROM tugas t
    JOIN kelas k ON t.id_kelas = k.id
    JOIN anggota_kelas ak ON k.id = ak.id_kelas
    LEFT JOIN pengerjaan p ON t.id = p.id_tugas AND p.id_siswa = ?
    WHERE ak.id_siswa = ?
    ORDER BY t.id DESC
    '''
    all_tugas = query_db(tugas_query, [siswa_id, siswa_id])
    
    # Get statistik
    total_tugas_pending = len([t for t in all_tugas if t['status'] == 'pending'])
    total_tugas_selesai = len([t for t in all_tugas if t['status'] == 'Selesai'])
    total_tugas_terlambat = 0  # Tidak ada logic terlambat karena tidak ada deadline
    
    # Calculate rata-rata nilai
    nilai_list = [t['nilai'] for t in all_tugas if t['nilai'] is not None]
    rata_rata_nilai = round(sum(nilai_list) / len(nilai_list), 1) if nilai_list else None
    
    # Calculate rata-rata nilai
    nilai_list = [t['nilai'] for t in all_tugas if t['nilai'] is not None]
    rata_rata_nilai = round(sum(nilai_list) / len(nilai_list), 1) if nilai_list else None
    
    # Get kelas list untuk filter
    kelas_list = query_db('''
    SELECT k.*, COUNT(t.id) as jumlah_tugas
    FROM kelas k 
    JOIN anggota_kelas ak ON k.id = ak.id_kelas 
    LEFT JOIN tugas t ON k.id = t.id_kelas
    WHERE ak.id_siswa = ?
    GROUP BY k.id
    ''', [siswa_id])
    
    return render_template('siswa/semua_tugas.html', 
                         all_tugas=all_tugas,
                         kelas_list=kelas_list,
                         total_tugas_pending=total_tugas_pending,
                         total_tugas_selesai=total_tugas_selesai,
                         total_tugas_terlambat=total_tugas_terlambat,
                         rata_rata_nilai=rata_rata_nilai)

@app.route('/siswa/masuk-kelas', methods=['POST'])
def masuk_kelas():
    if 'siswa_id' not in session:
        return redirect(url_for('index'))
    
    kode_kelas = request.form['kode_kelas'].upper().strip()
    siswa_id = session['siswa_id']
    
    # Cari kelas berdasarkan kode
    kelas = query_db('SELECT * FROM kelas WHERE kode_kelas = ?', [kode_kelas], one=True)
    
    if not kelas:
        # Tambahkan flash message jika diperlukan
        return redirect(url_for('dashboard_siswa'))
    
    # Cek apakah siswa sudah bergabung
    existing = query_db('SELECT * FROM anggota_kelas WHERE id_siswa = ? AND id_kelas = ?', 
                       [siswa_id, kelas['id']], one=True)
    
    if not existing:
        # Tambahkan siswa ke kelas
        execute_db('INSERT INTO anggota_kelas (id_siswa, id_kelas) VALUES (?, ?)',
                  [siswa_id, kelas['id']])
    
    return redirect(url_for('dashboard_siswa'))

# Tambahkan 3 fungsi ini di dalam app.py di bagian fungsi guru

@app.route('/guru/kelas/<int:id_kelas>/hapus', methods=['POST'])
def hapus_kelas(id_kelas):
    if 'guru_id' not in session:
        return redirect(url_for('index'))

    # Ambil semua tugas yang terkait dengan kelas ini untuk dihapus soalnya
    tugas_ids = query_db('SELECT id FROM tugas WHERE id_kelas = ?', [id_kelas])
    for tugas in tugas_ids:
        # Hapus semua soal dari setiap tugas
        execute_db('DELETE FROM soal WHERE id_tugas = ?', [tugas['id']])

    # Hapus semua tugas di kelas tersebut
    execute_db('DELETE FROM tugas WHERE id_kelas = ?', [id_kelas])
    # Hapus semua keanggotaan siswa di kelas tersebut
    execute_db('DELETE FROM anggota_kelas WHERE id_kelas = ?', [id_kelas])
    # Terakhir, hapus kelasnya
    execute_db('DELETE FROM kelas WHERE id = ? AND id_guru = ?', [id_kelas, session['guru_id']])
    
    return redirect(url_for('dashboard_guru'))

@app.route('/guru/tugas/<int:id_tugas>/hapus', methods=['POST'])
def hapus_tugas(id_tugas):
    if 'guru_id' not in session:
        return redirect(url_for('index'))

    # Dapatkan id_kelas sebelum tugas dihapus, untuk redirect kembali
    tugas = query_db('SELECT id_kelas FROM tugas WHERE id = ?', [id_tugas], one=True)
    if not tugas:
        return redirect(url_for('dashboard_guru'))
    id_kelas = tugas['id_kelas']

    # Hapus semua soal yang terkait dengan tugas ini
    execute_db('DELETE FROM soal WHERE id_tugas = ?', [id_tugas])
    # Hapus semua data pengerjaan siswa untuk tugas ini
    execute_db('DELETE FROM pengerjaan WHERE id_tugas = ?', [id_tugas])
    # Terakhir, hapus tugasnya
    execute_db('DELETE FROM tugas WHERE id = ?', [id_tugas])

    return redirect(url_for('kelas_guru', id_kelas=id_kelas))

@app.route('/guru/soal/<int:id_soal>/hapus', methods=['POST'])
def hapus_soal(id_soal):
    if 'guru_id' not in session:
        return redirect(url_for('index'))
        
    # Ambil id_tugas untuk redirect kembali
    soal = query_db('SELECT id_tugas FROM soal WHERE id = ?', [id_soal], one=True)
    if not soal:
        return redirect(url_for('dashboard_guru'))
    id_tugas = soal['id_tugas']
    
    # Hapus soal
    execute_db('DELETE FROM soal WHERE id = ?', [id_soal])
    
    # Dapatkan id_kelas dari tugas untuk redirect
    tugas = query_db('SELECT id_kelas FROM tugas WHERE id = ?', [id_tugas], one=True)
    id_kelas = tugas['id_kelas']

    return redirect(url_for('kelas_guru', id_kelas=id_kelas, _anchor='form-buat-tugas')) # Redirect kembali ke form tugas
    
if __name__ == '__main__':
    app.run(debug=True)