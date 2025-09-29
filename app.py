from flask import Flask, request, redirect, render_template_string, jsonify
import mercadopago

app = Flask(__name__)
sdk = mercadopago.SDK("APP_USR-175624831516814-092619-269acf2958344d39a43e45f33a0ffcd4-2711131519")

# Producto fijo
producto = {"title": "Camiseta Oficial", "unit_price": 50.00}

# Plantilla HTML con JS embebido para abrir el checkout en nueva ventana
INDEX_HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Comprar {{ producto.title }}</title>
</head>
<body>
    <h1>Comprar {{ producto.title }}</h1>
    <p>Precio unitario: S/ {{ producto.unit_price }}</p>
    
    {% if mensaje %}
        <p style="color:green;"><strong>{{ mensaje }}</strong></p>
    {% endif %}
    
    <form id="compraForm">
        Cantidad: <input type="number" id="cantidad" name="cantidad" value="1" min="1">
        <button type="submit">Comprar con Mercado Pago</button>
    </form>
    
    <script>
    document.getElementById('compraForm').addEventListener('submit', async function(e) {
        e.preventDefault(); // Evita el submit normal
        const cantidad = document.getElementById('cantidad').value;

        const response = await fetch("/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ cantidad: cantidad })
        });

        const data = await response.json();
        // Abrir checkout en ventana nueva
        window.open(data.init_point, "MP Checkout", "width=600,height=700");
    });
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def comprar():
    mensaje = request.args.get("mensaje", "")
    
    # POST: crear preferencia y devolver JSON
    if request.method == "POST":
        data = request.get_json()
        cantidad = int(data.get("cantidad", 1))
        if cantidad < 1:
            cantidad = 1

        item = {
            "title": producto["title"],
            "quantity": cantidad,
            "unit_price": producto["unit_price"]
        }

        preference_data = {
            "items": [item],
            "back_urls": {
                "success": "http://localhost:5000/success",
                "failure": "http://localhost:5000/failure",
                "pending": "http://localhost:5000/pending"
            }
        }

        preference_response = sdk.preference().create(preference_data)
        init_point = preference_response["response"]["init_point"]

        return jsonify({"init_point": init_point})

    return render_template_string(INDEX_HTML, producto=producto, mensaje=mensaje)

# Ruta de éxito
@app.route("/success")
def success():
    return """
    <script>
        if (window.opener) {
            window.opener.location.href = "/?mensaje=Pago+comprobado";
            window.close();
        }
    </script>
    <p>Redirigiendo...</p>
    """

# Ruta de fallo
@app.route("/failure")
def failure():
    return """
    <script>
        if (window.opener) {
            window.opener.location.href = "/?mensaje=Pago+fallido";
            window.close();
        }
    </script>
    <p>Redirigiendo...</p>
    """

# Ruta pendiente
@app.route("/pending")
def pending():
    return """
    <script>
        if (window.opener) {
            window.opener.location.href = "/?mensaje=Pago+pendiente";
            window.close();
        }
    </script>
    <p>Redirigiendo...</p>
    """

if __name__ == "__main__":
    app.run(debug=True)
