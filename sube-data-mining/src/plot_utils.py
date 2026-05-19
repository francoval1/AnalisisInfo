import matplotlib.pyplot as plt
import numpy as np


def formato_millones(valor, decimals=1):
    """Formatea un valor numérico a millones con coma decimal y sufijo 'M'.

    Ejemplos:
    1500000 -> '1,5 M'
    250000000 -> '250 M'
    Si el valor es menor a 1e6, lo muestra sin sufijo en formato entero.
    """
    try:
        v = float(valor)
    except Exception:
        return str(valor)
    if abs(v) >= 1e6:
        m = v / 1e6
        if abs(m) >= 100:
            s = f"{int(round(m))} M"
        else:
            s = f"{round(m, decimals):g} M"
        return s
    else:
        if float(v).is_integer():
            return f"{int(v)}"
        return f"{round(v, decimals)}"


def format_axis_millones(ax, axis='x', decimals=1):
    """Formatea las ticks de un eje en millones (sufijo M) y desactiva notación científica."""
    import matplotlib.ticker as mtick

    def millones_formatter(x, pos):
        return formato_millones(x, decimals=decimals)

    formatter = mtick.FuncFormatter(millones_formatter)
    if axis == 'x':
        ax.xaxis.set_major_formatter(formatter)
    else:
        ax.yaxis.set_major_formatter(formatter)
    # Nota: no usar ticklabel_format porque puede chocar con FuncFormatter
    # Dejar el formateador personalizado para mostrar valores en millones.


def etiquetar_barras(ax, orientacion='horizontal', separacion=3, decimals=1):
    """Agrega etiquetas de valor encima/al final de barras en un gráfico de barras.

    orientacion: 'horizontal' o 'vertical'
    """
    if orientacion == 'horizontal':
        x0, x1 = ax.get_xlim()
        rng = x1 - x0 if x1 - x0 != 0 else 1
        # separacion pequeño -> tratarlo como fracción del rango
        if separacion < 1:
            dx = separacion * rng
        else:
            dx = separacion
        for p in ax.patches:
            width = p.get_width()
            y = p.get_y() + p.get_height() / 2
            ax.text(width + dx, y, formato_millones(width, decimals=decimals), va='center')
    else:
        y0, y1 = ax.get_ylim()
        rng = y1 - y0 if y1 - y0 != 0 else 1
        if separacion < 1:
            dy = separacion * rng
        else:
            dy = separacion
        for p in ax.patches:
            height = p.get_height()
            x = p.get_x() + p.get_width() / 2
            ax.text(x, height + dy, formato_millones(height, decimals=decimals), ha='center')


def guardar_grafico(fig, ruta, dpi=150):
    fig.tight_layout()
    fig.savefig(ruta, dpi=dpi)
    plt.close(fig)
