import math
import matplotlib.pyplot as plt

class Pendulo:
    def __init__(self, 
                 theta0,                # Ângulo inial (rad)
                 omega0,                # Velocidade angular inicial (rad/s)
                 comprimento,           # Comprimento da haste com massa desprezível (m)
                 gravidade,             # Aceleração da gravidade (m/s^2)
                 dt,                    # Passos de tempo infinitesimais
                 t_final                # Tempo total da simulação
        ):
        self.theta0 = theta0
        self.omega0 = omega0
        self.comprimento = comprimento
        self.gravidade = gravidade
        self.dt = dt 
        self.t_final = t_final


    def get_aceleracao(self, theta):
        alpha = -(self.gravidade / self.comprimento) * math.sin(theta)
        return alpha

    def loop_simulacao(self):
        tempo = 0

        for t in range(0, int(self.t_final / self.dt)):
            alpha = self.get_aceleracao(self.theta0)

            # Método de Euler-Cromer
            omega = omega + alpha*self.dt
            theta = theta + alpha*self.dt
            
            tempo.append(tempo)

            tempo = tempo + dt

            
        


def simular_pendulo(
    theta0,          # ângulo inicial (rad)
    omega0,          # velocidade angular inicial (rad/s)
    comprimento,     # comprimento da haste (m)
    gravidade,       # aceleração da gravidade (m/s²)
    dt,              # passo de tempo
    t_final          # tempo total da simulação
):
    # Listas para guardar resultados
    tempos = []
    thetas = []
    omegas = []
    alfas = []

    # Condições iniciais
    theta = theta0
    omega = omega0

    t = 0
    while t <= t_final:
        # Aceleração angular (equação não linear do pêndulo)
        alfa = -(gravidade / comprimento) * math.sin(theta)

        # Método de Euler-Cromer
        omega += alfa * dt
        theta += omega * dt

        # Salva dados
        tempos.append(t)
        thetas.append(theta)
        omegas.append(omega)
        alfas.append(alfa)

        t += dt

    return tempos, thetas, omegas, alfas


# ===========================
#        TESTE
# ===========================
if __name__ == "__main__":
    theta0 = 0.8     # rad (~46°)
    omega0 = 0
    comprimento = 1
    gravidade = 9.80665
    dt = 0.001
    t_final = 10     # segundos

    tempos, thetas, omegas, alfas = simular_pendulo(theta0, omega0, comprimento, gravidade, dt, t_final)

    # Gráfico do ângulo
    plt.plot(tempos, thetas)
    plt.title("Movimento do Pêndulo Simples")
    plt.xlabel("Tempo (s)")
    plt.ylabel("Ângulo (rad)")
    plt.grid(True)
    plt.show()

