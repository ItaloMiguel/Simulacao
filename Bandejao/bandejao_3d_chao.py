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

a = 0.45   # comprimento da bandeja
b = 0.30   # largura da bandeja

# coeficientes de colisão
restituicao = 0.35      # quique vertical
amort_rot = 0.5         # perda de rotação no impacto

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
# INTEGRAÇÃO COM COLISÃO
# =====================================
dt = 0.01
t_final = 4.0
t_vals = [0]
Y_vals = [Y0]

t = 0
Y = np.array(Y0)

while t < t_final:
    sol = solve_ivp(
        sistema,
        (t, t + dt),
        Y,
        t_eval=[t + dt]
    )

    Y = sol.y[:, -1]
    t += dt

    # --- colisão com o chão ---
    z_min = 0.02  # altura mínima do centro de massa

    if Y[2] <= z_min and Y[3] < 0:
        Y[2] = z_min
        Y[3] = -restituicao * Y[3]
        Y[5] *= amort_rot

        # critério de parada (bandeja parou)
        if abs(Y[3]) < 0.05:
            Y[3] = 0
            Y[5] = 0

    t_vals.append(t)
    Y_vals.append(Y.copy())

Y_vals = np.array(Y_vals)

# =====================================
# BANDEJA 3D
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
# ANIMAÇÃO 3D COM CHÃO
# =====================================
fig = plt.figure()
ax = fig.add_subplot(111, projection="3d")

ax.set_xlim(-2, 2)
ax.set_ylim(-1, 1)
ax.set_zlim(0, 2.2)

ax.set_xlabel("X")
ax.set_ylabel("Y")
ax.set_zlabel("Z (altura)")
ax.set_title("Bandeja caindo com rotação, arrasto e chão")

# desenha o chão
Xg, Yg = np.meshgrid(np.linspace(-2, 2, 10), np.linspace(-1, 1, 10))
Zg = np.zeros_like(Xg)
ax.plot_surface(Xg, Yg, Zg, alpha=0.2)

linha, = ax.plot([], [], [], lw=2)

def update(i):
    x, z, theta = Y_vals[i, 0], Y_vals[i, 2], Y_vals[i, 4]
    pts = bandeja_3d(x, z, theta)

    linha.set_data(pts[:, 0], pts[:, 1])
    linha.set_3d_properties(pts[:, 2])
    return linha,

ani = FuncAnimation(
    fig,
    update,
    frames=len(Y_vals),
    interval=25
)

ax.view_init(elev=25, azim=45)
plt.show()

