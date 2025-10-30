from flask import Flask, request, jsonify, render_template_string
from datetime import datetime, timedelta
import json

app = Flask(__name__)

# Base de datos simulada en memoria
libros = []
usuarios = []
prestamos = []

# HTML Template embebido
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Sistema Biblioteca</title>
    <style>
        body { font-family: Arial; margin: 20px; background: #f5f5f5; }
        .container { max-width: 900px; margin: auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; }
        h2 { color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
        button { padding: 10px 20px; margin: 5px; cursor: pointer; background: #3498db; color: white; border: none; border-radius: 4px; }
        button:hover { background: #2980b9; }
        input { padding: 10px; margin: 5px; border: 1px solid #ddd; border-radius: 4px; width: 200px; }
        .libro { border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 4px; background: #f9f9f9; }
        .libro strong { color: #2c3e50; font-size: 16px; }
        .status { display: inline-block; padding: 3px 8px; border-radius: 3px; font-size: 12px; }
        .disponible { background: #2ecc71; color: white; }
        .agotado { background: #e74c3c; color: white; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📚 Sistema de Gestión de Biblioteca</h1>
        
        <h2>Agregar Nuevo Libro</h2>
        <div>
            <input type="text" id="titulo" placeholder="Título del libro">
            <input type="text" id="autor" placeholder="Autor">
            <input type="number" id="anio" placeholder="Año de publicación">
            <input type="number" id="copias" placeholder="Copias (default: 5)" value="5">
            <button onclick="agregarLibro()">➕ Agregar Libro</button>
        </div>
        
        <h2>Catálogo de Libros</h2>
        <div id="libros"></div>
        
        <h2>Gestión de Usuarios</h2>
        <div>
            <input type="text" id="nombreUsuario" placeholder="Nombre completo">
            <input type="email" id="emailUsuario" placeholder="Email">
            <input type="tel" id="telefonoUsuario" placeholder="Teléfono">
            <button onclick="agregarUsuario()">➕ Agregar Usuario</button>
        </div>
        <div id="usuarios"></div>
        
        <h2>Crear Préstamo</h2>
        <div>
            <input type="number" id="libroIdPrestamo" placeholder="ID del Libro">
            <input type="number" id="usuarioIdPrestamo" placeholder="ID del Usuario">
            <button onclick="crearPrestamo()">📖 Crear Préstamo</button>
        </div>
        
        <h2>Préstamos Activos</h2>
        <div id="prestamos"></div>
    </div>
    
    <script>
        function agregarLibro() {
            const titulo = document.getElementById('titulo').value;
            const autor = document.getElementById('autor').value;
            const anio = document.getElementById('anio').value;
            const copias = document.getElementById('copias').value;
            
            if (!titulo || !autor || !anio) {
                alert('Por favor completa todos los campos');
                return;
            }
            
            fetch('/api/libros', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({titulo, autor, anio: parseInt(anio), copias: parseInt(copias)})
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                } else {
                    alert('✅ Libro agregado exitosamente');
                    cargarLibros();
                    document.getElementById('titulo').value = '';
                    document.getElementById('autor').value = '';
                    document.getElementById('anio').value = '';
                }
            })
            .catch(err => alert('Error: ' + err));
        }
        
        function cargarLibros() {
            fetch('/api/libros')
                .then(response => response.json())
                .then(data => {
                    const container = document.getElementById('libros');
                    if (data.length === 0) {
                        container.innerHTML = '<p>No hay libros registrados</p>';
                        return;
                    }
                    container.innerHTML = '';
                    data.forEach(libro => {
                        const status = libro.copias_disponibles > 0 ? 
                            '<span class="status disponible">Disponible</span>' : 
                            '<span class="status agotado">Agotado</span>';
                        container.innerHTML += `
                            <div class="libro">
                                <strong>${libro.titulo}</strong> - ${libro.autor} (${libro.anio}) ${status}
                                <br>📚 Copias totales: ${libro.copias} | Disponibles: ${libro.copias_disponibles}
                                <br><small>ID: ${libro.id} | Registrado: ${libro.fecha_registro}</small>
                            </div>
                        `;
                    });
                });
        }
        
        function agregarUsuario() {
            const nombre = document.getElementById('nombreUsuario').value;
            const email = document.getElementById('emailUsuario').value;
            const telefono = document.getElementById('telefonoUsuario').value;
            
            if (!nombre) {
                alert('El nombre es obligatorio');
                return;
            }
            
            fetch('/api/usuarios', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({nombre, email, telefono})
            })
            .then(response => response.json())
            .then(data => {
                alert('✅ Usuario agregado: ' + data.nombre);
                cargarUsuarios();
                document.getElementById('nombreUsuario').value = '';
                document.getElementById('emailUsuario').value = '';
                document.getElementById('telefonoUsuario').value = '';
            });
        }
        
        function cargarUsuarios() {
            fetch('/api/usuarios')
                .then(response => response.json())
                .then(data => {
                    const container = document.getElementById('usuarios');
                    if (data.length === 0) {
                        container.innerHTML = '<p>No hay usuarios registrados</p>';
                        return;
                    }
                    container.innerHTML = '<h3>Usuarios Registrados:</h3>';
                    data.forEach(usuario => {
                        container.innerHTML += `
                            <div class="libro">
                                <strong>${usuario.nombre}</strong> (ID: ${usuario.id})
                                <br>📧 ${usuario.email} | 📞 ${usuario.telefono}
                            </div>
                        `;
                    });
                });
        }
        
        function crearPrestamo() {
            const libro_id = document.getElementById('libroIdPrestamo').value;
            const usuario_id = document.getElementById('usuarioIdPrestamo').value;
            
            if (!libro_id || !usuario_id) {
                alert('Debes proporcionar ID de libro y usuario');
                return;
            }
            
            fetch('/api/prestamos', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    libro_id: parseInt(libro_id),
                    usuario_id: parseInt(usuario_id)
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('❌ Error: ' + data.error);
                } else {
                    alert('✅ Préstamo creado exitosamente');
                    cargarPrestamos();
                    cargarLibros();
                }
            });
        }
        
        function cargarPrestamos() {
            fetch('/api/prestamos')
                .then(response => response.json())
                .then(data => {
                    const container = document.getElementById('prestamos');
                    const activos = data.filter(p => !p.devuelto);
                    if (activos.length === 0) {
                        container.innerHTML = '<p>No hay préstamos activos</p>';
                        return;
                    }
                    container.innerHTML = '';
                    activos.forEach(prestamo => {
                        container.innerHTML += `
                            <div class="libro">
                                📖 Préstamo ID: ${prestamo.id} | Libro: ${prestamo.libro_id} | Usuario: ${prestamo.usuario_id}
                                <br>📅 Prestado: ${prestamo.fecha_prestamo} | Vence: ${prestamo.fecha_devolucion_esperada}
                                <br><button onclick="devolverLibro(${prestamo.id})">✅ Devolver</button>
                            </div>
                        `;
                    });
                });
        }
        
        function devolverLibro(prestamoId) {
            fetch('/api/prestamos/' + prestamoId + '/devolver', {
                method: 'PUT'
            })
            .then(response => response.json())
            .then(data => {
                if (data.multa > 0) {
                    alert('Libro devuelto con multa de $' + data.multa);
                } else {
                    alert('✅ Libro devuelto a tiempo');
                }
                cargarPrestamos();
                cargarLibros();
            });
        }
        
        // Cargar datos al iniciar
        cargarLibros();
        cargarUsuarios();
        cargarPrestamos();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

# CODE SMELL #1: Función muy larga con múltiples responsabilidades
@app.route('/api/libros', methods=['POST'])
def agregar_libro():
    data = request.get_json()
    
    # Validación inline sin extraer
    if not data:
        return jsonify({'error': 'No data'}), 400
    if 'titulo' not in data or data['titulo'] == '':
        return jsonify({'error': 'Titulo requerido'}), 400
    if 'autor' not in data or data['autor'] == '':
        return jsonify({'error': 'Autor requerido'}), 400
    if 'anio' not in data:
        return jsonify({'error': 'Anio requerido'}), 400
    
    # Validar año
    try:
        anio = int(data['anio'])
        if anio < 1000 or anio > 2025:
            return jsonify({'error': 'Anio invalido'}), 400
    except:
        return jsonify({'error': 'Anio debe ser numero'}), 400
    
    # Verificar duplicados
    for l in libros:
        if l['titulo'].lower() == data['titulo'].lower() and l['autor'].lower() == data['autor'].lower():
            return jsonify({'error': 'Libro ya existe'}), 400
    
    # Crear ID
    if len(libros) == 0:
        nuevo_id = 1
    else:
        nuevo_id = max([l['id'] for l in libros]) + 1
    
    # Crear libro
    libro = {
        'id': nuevo_id,
        'titulo': data['titulo'],
        'autor': data['autor'],
        'anio': anio,
        'copias': data.get('copias', 5),
        'copias_disponibles': data.get('copias', 5),
        'fecha_registro': datetime.now().strftime('%Y-%m-%d')
    }
    
    libros.append(libro)
    return jsonify(libro), 201

@app.route('/api/libros', methods=['GET'])
def listar_libros():
    return jsonify(libros), 200

@app.route('/api/libros/<int:libro_id>', methods=['GET'])
def obtener_libro(libro_id):
    for l in libros:
        if l['id'] == libro_id:
            return jsonify(l), 200
    return jsonify({'error': 'Libro no encontrado'}), 404

# CODE SMELL #2: Nombres de variables poco descriptivos
@app.route('/api/usuarios', methods=['POST'])
def agregar_usuario():
    datos_request = request.get_json()
    
    if not datos_request or 'nombre' not in datos_request:
        return jsonify({'error': 'Datos invalidos'}), 400
    
    # Generar ID autoincremental
    if len(usuarios) == 0:
        nuevo_id = 1
    else:
        nuevo_id = max([usuario['id'] for usuario in usuarios]) + 1
    
    nuevo_usuario = {
        'id': nuevo_id,
        'nombre': datos_request['nombre'],
        'email': datos_request.get('email', ''),
        'telefono': datos_request.get('telefono', ''),
        'fecha_registro': datetime.now().strftime('%Y-%m-%d'),
        'activo': True
    }
    
    usuarios.append(nuevo_usuario)
    return jsonify(nuevo_usuario), 201

@app.route('/api/usuarios', methods=['GET'])
def listar_usuarios():
    return jsonify(usuarios), 200

# CODE SMELL #3: Números mágicos sin constantes
@app.route('/api/prestamos', methods=['POST'])
def crear_prestamo():
    data = request.get_json()
    
    if not data or 'libro_id' not in data or 'usuario_id' not in data:
        return jsonify({'error': 'Datos incompletos'}), 400
    
    # Buscar libro
    libro = None
    for l in libros:
        if l['id'] == data['libro_id']:
            libro = l
            break
    
    if not libro:
        return jsonify({'error': 'Libro no encontrado'}), 404
    
    # Verificar disponibilidad
    if libro['copias_disponibles'] <= 0:
        return jsonify({'error': 'No hay copias disponibles'}), 400
    
    # Buscar usuario
    usuario = None
    for u in usuarios:
        if u['id'] == data['usuario_id']:
            usuario = u
            break
    
    if not usuario:
        return jsonify({'error': 'Usuario no encontrado'}), 404
    
    # Verificar límite de préstamos
    prestamos_activos = 0
    for p in prestamos:
        if p['usuario_id'] == usuario['id'] and p['devuelto'] == False:
            prestamos_activos += 1
    
    if prestamos_activos >= 3:  # NUMERO MAGICO
        return jsonify({'error': 'Usuario tiene el maximo de prestamos'}), 400
    
    # Crear préstamo
    if len(prestamos) == 0:
        prestamo_id = 1
    else:
        prestamo_id = max([p['id'] for p in prestamos]) + 1
    
    fecha_prestamo = datetime.now()
    fecha_devolucion = fecha_prestamo + timedelta(days=14)  # NUMERO MAGICO
    
    prestamo = {
        'id': prestamo_id,
        'libro_id': libro['id'],
        'usuario_id': usuario['id'],
        'fecha_prestamo': fecha_prestamo.strftime('%Y-%m-%d'),
        'fecha_devolucion_esperada': fecha_devolucion.strftime('%Y-%m-%d'),
        'fecha_devolucion_real': None,
        'devuelto': False,
        'multa': 0.0
    }
    
    libro['copias_disponibles'] -= 1
    prestamos.append(prestamo)
    
    return jsonify(prestamo), 201

@app.route('/api/prestamos/<int:prestamo_id>/devolver', methods=['PUT'])
def devolver_libro(prestamo_id):
    prestamo = None
    for p in prestamos:
        if p['id'] == prestamo_id:
            prestamo = p
            break
    
    if not prestamo:
        return jsonify({'error': 'Prestamo no encontrado'}), 404
    
    if prestamo['devuelto']:
        return jsonify({'error': 'Libro ya devuelto'}), 400
    
    # Marcar como devuelto
    fecha_devolucion_real = datetime.now()
    prestamo['fecha_devolucion_real'] = fecha_devolucion_real.strftime('%Y-%m-%d')
    prestamo['devuelto'] = True
    
    # Calcular multa por retraso
    fecha_esperada = datetime.strptime(prestamo['fecha_devolucion_esperada'], '%Y-%m-%d')
    if fecha_devolucion_real > fecha_esperada:
        dias_retraso = (fecha_devolucion_real - fecha_esperada).days
        prestamo['multa'] = dias_retraso * 2.5  # NUMERO MAGICO - $2.5 por día
    
    # Devolver copia al inventario
    for l in libros:
        if l['id'] == prestamo['libro_id']:
            l['copias_disponibles'] += 1
            break
    
    return jsonify(prestamo), 200

@app.route('/api/prestamos', methods=['GET'])
def listar_prestamos():
    return jsonify(prestamos), 200

# CODE SMELL #4: Código duplicado
@app.route('/api/reportes/libros-populares', methods=['GET'])
def libros_populares():
    conteo = {}
    for p in prestamos:
        if p['libro_id'] not in conteo:
            conteo[p['libro_id']] = 0
        conteo[p['libro_id']] += 1
    
    resultado = []
    for libro_id, total in conteo.items():
        for l in libros:
            if l['id'] == libro_id:
                resultado.append({
                    'libro': l['titulo'],
                    'autor': l['autor'],
                    'prestamos': total
                })
                break
    
    # Ordenar por prestamos (bubble sort - ineficiente)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            if resultado[j]['prestamos'] > resultado[i]['prestamos']:
                temp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = temp
    
    return jsonify(resultado[:5]), 200

# CODE SMELL #5: Mismo patrón duplicado
@app.route('/api/reportes/usuarios-morosos', methods=['GET'])
def usuarios_morosos():
    morosos = {}
    for p in prestamos:
        if p['multa'] > 0:
            if p['usuario_id'] not in morosos:
                morosos[p['usuario_id']] = 0
            morosos[p['usuario_id']] += p['multa']
    
    resultado = []
    for usuario_id, multa_total in morosos.items():
        for u in usuarios:
            if u['id'] == usuario_id:
                resultado.append({
                    'usuario': u['nombre'],
                    'email': u['email'],
                    'multa_total': multa_total
                })
                break
    
    # Ordenar por multa (mismo bubble sort duplicado)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            if resultado[j]['multa_total'] > resultado[i]['multa_total']:
                temp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = temp
    
    return jsonify(resultado), 200

# CODE SMELL #6: Complejidad ciclomática alta
@app.route('/api/buscar', methods=['GET'])
def buscar():
    q = request.args.get('q', '')
    tipo = request.args.get('tipo', 'libro')
    
    resultados = []
    
    if tipo == 'libro':
        if q:
            for l in libros:
                if q.lower() in l['titulo'].lower() or q.lower() in l['autor'].lower():
                    resultados.append(l)
        else:
            resultados = libros
    elif tipo == 'usuario':
        if q:
            for u in usuarios:
                if q.lower() in u['nombre'].lower() or q.lower() in u.get('email', '').lower():
                    resultados.append(u)
        else:
            resultados = usuarios
    elif tipo == 'prestamo':
        if q:
            try:
                qid = int(q)
                for p in prestamos:
                    if p['id'] == qid or p['libro_id'] == qid or p['usuario_id'] == qid:
                        resultados.append(p)
            except:
                pass
        else:
            resultados = prestamos
    else:
        return jsonify({'error': 'Tipo no valido'}), 400
    
    return jsonify(resultados), 200

# Inicializar con datos de ejemplo
def inicializar_datos():
    global libros, usuarios, prestamos
    
    libros = [
        {'id': 1, 'titulo': 'Cien Años de Soledad', 'autor': 'Gabriel García Márquez', 
         'anio': 1967, 'copias': 5, 'copias_disponibles': 3, 'fecha_registro': '2024-01-15'},
        {'id': 2, 'titulo': 'Don Quijote de la Mancha', 'autor': 'Miguel de Cervantes',
         'anio': 1605, 'copias': 3, 'copias_disponibles': 2, 'fecha_registro': '2024-01-15'},
        {'id': 3, 'titulo': '1984', 'autor': 'George Orwell',
         'anio': 1949, 'copias': 4, 'copias_disponibles': 4, 'fecha_registro': '2024-01-20'}
    ]
    
    usuarios = [
        {'id': 1, 'nombre': 'Juan Pérez', 'email': 'juan@email.com', 
         'telefono': '555-0001', 'fecha_registro': '2024-01-10', 'activo': True},
        {'id': 2, 'nombre': 'María González', 'email': 'maria@email.com',
         'telefono': '555-0002', 'fecha_registro': '2024-01-12', 'activo': True}
    ]
    
    prestamos = [
        {'id': 1, 'libro_id': 1, 'usuario_id': 1, 'fecha_prestamo': '2024-01-20',
         'fecha_devolucion_esperada': '2024-02-03', 'fecha_devolucion_real': None,
         'devuelto': False, 'multa': 0.0},
        {'id': 2, 'libro_id': 2, 'usuario_id': 2, 'fecha_prestamo': '2024-01-18',
         'fecha_devolucion_esperada': '2024-02-01', 'fecha_devolucion_real': '2024-02-05',
         'devuelto': True, 'multa': 10.0}
    ]

if __name__ == '__main__':
    inicializar_datos()
    print("="*60)
    print("🚀 Sistema de Biblioteca iniciado exitosamente")
    print("="*60)
    print("📍 URL: http://localhost:5000")
    print("📚 Libros iniciales: 3")
    print("👥 Usuarios iniciales: 2")
    print("📖 Préstamos de ejemplo: 2")
    print("="*60)
    print("Presiona CTRL+C para detener el servidor")
    print("="*60)
    app.run(debug=True, port=5000)