import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from scipy.integrate import solve_ivp

# =====================================
# PARÂMETROS FÍSICOS
# =====================================
g = 9.81          # gravidade (m/s^2)
c = 0.4           # coeficiente de arrasto translacional
gamma = 0.08      # coeficiente de arrasto rotacional

a = 0.45          # comprimento da bandeja (m)
b = 0.30          # largura da bandeja (m)

# =====================================
# MASSA VARIÁVEL
# =====================================
m0 = 1.8          # massa inicial (kg)
alpha = 0.25      # taxa de perda de massa (kg/s)
m_min = 0.6       # massa mínima (kg)

def m(t):
    return max(m0 - alpha*t, m_min)

def dm_dt(t):
    return -alpha if m(t) > m_min else 0.0

def I(t):
    return (1/12) * m(t) * (a**2 + b**2)

def dI_dt(t):
    return (1/12) * dm_dt(t) * (a**2 + b**2)

# =====================================
# SISTEMA DE EDOs
# =====================================
def sistema(t, Y):
    x, vx, y, vy, theta, omega = Y

    mt = m(t)
    dmt = dm_dt(t)
    It = I(t)
    dIt = dI_dt(t)

    dxdt = vx
    dvxdt = -(dmt + c)/mt * vx

    dydt = vy
    dvydt = -g - (dmt + c)/mt * vy

    dthetadt = omega
    domegadt = -(dIt + gamma)/It * omega

    return [dxdt, dvxdt, dydt, dvydt, dthetadt, domegadt]

# =====================================
# CONDIÇÕES INICIAIS
# =====================================
Y0 = [
    0.0,     # x inicial
    1.2,     # vx inicial (empurrão torto)
    1.6,     # y inicial
    0.0,     # vy inicial
    0.0,     # ângulo inicial
    9.0      # velocidade angular inicial (rad/s)
]

# =====================================
# INTEGRAÇÃO NUMÉRICA
# =====================================
t_span = (0, 3.0)
t_eval = np.linspace(*t_span, 600)

sol = solve_ivp(
    sistema,
    t_span,
    Y0,
    t_eval=t_eval,
    method="RK45"
)

# =====================================
# FUNÇÃO PARA DESENHAR A BANDEJA
# =====================================
def bandeja(x, y, theta):
    R = np.array([
        [np.cos(theta), -np.sin(theta)],
        [np.sin(theta),  np.cos(theta)]
    ])

    cantos = np.array([
        [-a/2, -b/2],
        [ a/2, -b/2],
        [ a/2,  b/2],
        [-a/2,  b/2],
        [-a/2, -b/2]
    ])

    return (R @ cantos.T).T + np.array([x, y])

# =====================================
# ANIMAÇÃO
# =====================================
fig, ax = plt.subplots()
ax.set_aspect("equal")
ax.set_xlim(-2, 2)
ax.set_ylim(-0.5, 2.2)
ax.set_title("Simulação: bandeja caindo com rotação e arrasto do ar")

linha, = ax.plot([], [], lw=2)

def update(i):
    x = sol.y[0, i]
    y = sol.y[2, i]
    theta = sol.y[4, i]

    pts = bandeja(x, y, theta)
    linha.set_data(pts[:, 0], pts[:, 1])
    return linha,

ani = FuncAnimation(
    fig,
    update,
    frames=len(t_eval),
    interval=25
)

plt.show()

