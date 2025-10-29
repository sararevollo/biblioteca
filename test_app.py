import pytest
from app import app, libros, usuarios, prestamos, inicializar_datos

@pytest.fixture
def client():
    """Fixture que proporciona un cliente de prueba"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        inicializar_datos()
        yield client

def test_listar_libros(client):
    """Prueba que se listen los libros correctamente"""
    response = client.get('/api/libros')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) > 0
    assert 'titulo' in data[0]
    print("✅ Test listar libros: PASÓ")

def test_agregar_libro(client):
    """Prueba agregar un nuevo libro"""
    nuevo_libro = {
        'titulo': 'El Principito',
        'autor': 'Antoine de Saint-Exupéry',
        'anio': 1943
    }
    response = client.post('/api/libros', json=nuevo_libro)
    assert response.status_code == 201
    data = response.get_json()
    assert data['titulo'] == 'El Principito'
    print("✅ Test agregar libro: PASÓ")

def test_agregar_libro_sin_titulo(client):
    """Prueba validación de título requerido"""
    libro_invalido = {
        'autor': 'Autor Test',
        'anio': 2020
    }
    response = client.post('/api/libros', json=libro_invalido)
    assert response.status_code == 400
    print("✅ Test validación título: PASÓ")

def test_agregar_libro_anio_invalido(client):
    """Prueba validación de año inválido"""
    libro_invalido = {
        'titulo': 'Test',
        'autor': 'Test',
        'anio': 3000
    }
    response = client.post('/api/libros', json=libro_invalido)
    assert response.status_code == 400
    print("✅ Test validación año: PASÓ")

def test_listar_usuarios(client):
    """Prueba listar usuarios"""
    response = client.get('/api/usuarios')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    print("✅ Test listar usuarios: PASÓ")

def test_agregar_usuario(client):
    """Prueba agregar un nuevo usuario"""
    nuevo_usuario = {
        'nombre': 'Pedro López',
        'email': 'pedro@test.com',
        'telefono': '555-9999'
    }
    response = client.post('/api/usuarios', json=nuevo_usuario)
    assert response.status_code == 201
    data = response.get_json()
    assert data['nombre'] == 'Pedro López'
    print("✅ Test agregar usuario: PASÓ")

def test_crear_prestamo(client):
    """Prueba crear un préstamo"""
    prestamo_data = {
        'libro_id': 3,
        'usuario_id': 1
    }
    response = client.post('/api/prestamos', json=prestamo_data)
    assert response.status_code == 201
    data = response.get_json()
    assert data['libro_id'] == 3
    assert data['devuelto'] == False
    print("✅ Test crear préstamo: PASÓ")

def test_crear_prestamo_libro_inexistente(client):
    """Prueba crear préstamo con libro que no existe"""
    prestamo_data = {
        'libro_id': 999,
        'usuario_id': 1
    }
    response = client.post('/api/prestamos', json=prestamo_data)
    assert response.status_code == 404
    print("✅ Test libro inexistente: PASÓ")

def test_devolver_libro(client):
    """Prueba devolver un libro prestado"""
    response = client.put('/api/prestamos/1/devolver')
    assert response.status_code == 200
    data = response.get_json()
    assert data['devuelto'] == True
    print("✅ Test devolver libro: PASÓ")

def test_buscar_libros(client):
    """Prueba la funcionalidad de búsqueda"""
    response = client.get('/api/buscar?q=soledad&tipo=libro')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) > 0
    print("✅ Test búsqueda: PASÓ")

def test_reportes_libros_populares(client):
    """Prueba el reporte de libros populares"""
    response = client.get('/api/reportes/libros-populares')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    print("✅ Test reporte libros populares: PASÓ")

def test_reportes_usuarios_morosos(client):
    """Prueba el reporte de usuarios morosos"""
    response = client.get('/api/reportes/usuarios-morosos')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    print("✅ Test reporte morosos: PASÓ")