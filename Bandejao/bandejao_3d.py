import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from scipy.integrate import solve_ivp
from mpl_toolkits.mplot3d import Axes3D

# =====================================
# PARÂMETROS FÍSICOS
# =====================================
g = 9.81
c = 0.4
gamma = 0.08

a = 0.45   # comprimento
b = 0.30   # largura

# =====================================
# MASSA VARIÁVEL
# =====================================
m0 = 1.8
alpha = 0.25
m_min = 0.6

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
    x, vx, z, vz, theta, omega = Y

    mt = m(t)
    dmt = dm_dt(t)
    It = I(t)
    dIt = dI_dt(t)

    dxdt = vx
    dvxdt = -(dmt + c)/mt * vx

    dzdt = vz
    dvzdt = -g - (dmt + c)/mt * vz

    dthetadt = omega
    domegadt = -(dIt + gamma)/It * omega

    return [dxdt, dvxdt, dzdt, dvzdt, dthetadt, domegadt]

# =====================================
# CONDIÇÕES INICIAIS
# =====================================
Y0 = [
    0.0,    # x
    1.2,    # vx
    1.8,    # z (altura)
    0.0,    # vz
    0.0,    # theta
    9.0     # omega
]

# =====================================
# INTEGRAÇÃO
# =====================================
t_span = (0, 3.0)
t_eval = np.linspace(*t_span, 600)

sol = solve_ivp(
    sistema,
    t_span,
    Y0,
    t_eval=t_eval
)

# =====================================
# BANDEJA EM 3D
# =====================================
def bandeja_3d(x, z, theta):
    R = np.array([
        [np.cos(theta), -np.sin(theta), 0],
        [np.sin(theta),  np.cos(theta), 0],
        [0,              0,             1]
    ])

    cantos = np.array([
        [-a/2, -b/2, 0],
        [ a/2, -b/2, 0],
        [ a/2,  b/2, 0],
        [-a/2,  b/2, 0],
        [-a/2, -b/2, 0]
    ])

    pts = (R @ cantos.T).T
    pts[:, 0] += x
    pts[:, 2] += z

    return pts

# =====================================
# ANIMAÇÃO 3D
# =====================================
fig = plt.figure()
ax = fig.add_subplot(111, projection="3d")

ax.set_xlim(-2, 2)
ax.set_ylim(-1, 1)
ax.set_zlim(0, 2.2)

ax.set_xlabel("X")
ax.set_ylabel("Y")
ax.set_zlabel("Z (altura)")
ax.set_title("Bandeja caindo com rotação, arrasto e massa variável")

linha, = ax.plot([], [], [], lw=2)

def update(i):
    x = sol.y[0, i]
    z = sol.y[2, i]
    theta = sol.y[4, i]

    pts = bandeja_3d(x, z, theta)
    linha.set_data(pts[:, 0], pts[:, 1])
    linha.set_3d_properties(pts[:, 2])

    return linha,

ani = FuncAnimation(
    fig,
    update,
    frames=len(t_eval),
    interval=25
)

plt.show()

