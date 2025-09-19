# utils/helpers.py
import re

def clean_and_convert_price(price_text: str) -> float:
    """
    Limpia el texto de un precio (ej: '$ 123.456,00') y lo convierte a un float.
    
    El sitio usa formato Colombiano: $ 1.234.567,89 (punto como separador de miles, coma como decimal).
    """
    # Eliminar símbolos de moneda y espacios, reemplazar punto por vacío (separador de miles), 
    # y reemplazar la coma por punto (separador decimal para Python/float).
    cleaned_text = price_text.replace('$', '').replace(' ', '').replace('.', '').replace(',', '.')
    
    try:
        return float(cleaned_text)
    except ValueError:
        print(f"Advertencia: No se pudo convertir '{price_text}' a float. Texto limpiado: '{cleaned_text}'")
        return 0.0