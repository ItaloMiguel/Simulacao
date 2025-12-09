import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
import matplotlib.animation as animation
from mpl_toolkits.mplot3d import Axes3D

class RelativisticCoupledPendulums:
    def __init__(self, num_pendulums=5, length=1.0, mass=1.0, k=10.0, g=9.8, c=10.0):
        self.num_pendulums = num_pendulums
        self.length = length
        self.mass = mass
        self.k = k  # constante de acoplamento
        self.g = g
        self.c = c  # "velocidade da luz" no nosso sistema (escala reduzida)
        
        # Arrays para armazenar histórico
        self.time_history = []
        self.theta_history = []
        self.omega_history = []
        self.causality_violation_history = []
        
    def relativistic_gamma(self, v):
        """Fator gamma relativístico"""
        return 1.0 / np.sqrt(1.0 - (v/self.c)**2)
    
    def equations_of_motion(self, t, y, temperature=0.0):
        """Equações do movimento com efeitos relativísticos e ruído térmico"""
        theta = y[:self.num_pendulums]
        omega = y[self.num_pendulums:]
        
        dtheta_dt = omega.copy()
        domega_dt = np.zeros(self.num_pendulums)
        
        # Ruído térmico (calor)
        thermal_noise = np.random.normal(0, temperature, self.num_pendulums)
        
        for i in range(self.num_pendulums):
            # Termo gravitacional relativístico
            gamma = self.relativistic_gamma(self.length * omega[i])
            gravitational_term = -(self.g / self.length) * np.sin(theta[i]) / gamma
            
            # Termos de acoplamento com os vizinhos
            coupling_term = 0.0
            if i > 0:
                coupling_term += self.k * (theta[i-1] - theta[i])
            if i < self.num_pendulums - 1:
                coupling_term += self.k * (theta[i+1] - theta[i])
            coupling_term /= (self.mass * self.length**2)
            
            # Efeito relativístico na massa
            relativistic_mass_correction = 1.0 / gamma
            
            domega_dt[i] = (gravitational_term + coupling_term) * relativistic_mass_correction + thermal_noise[i]
        
        return np.concatenate([dtheta_dt, domega_dt])
    
    def check_causality_violation(self, theta, omega):
        """Verifica violações de causalidade baseado na velocidade de propagação"""
        violations = 0
        
        for i in range(1, self.num_pendulums):
            # Calcula a velocidade de propagação de informação entre pêndulos
            propagation_speed = abs((theta[i] - theta[i-1]) / (0.01))  # dt assumido pequeno
            
            # Se a velocidade de propagação excede c, temos violação de causalidade
            if propagation_speed > self.c:
                violations += 1
                
        return violations
    
    def simulate(self, t_span, y0, temperature=0.0, dt=0.01):
        """Executa a simulação"""
        t_eval = np.arange(t_span[0], t_span[1], dt)
        
        def wrapped_equations(t, y):
            return self.equations_of_motion(t, y, temperature)
        
        solution = solve_ivp(wrapped_equations, t_span, y0, t_eval=t_eval, method='RK45')
        
        # Armazena resultados
        self.time_history = solution.t
        self.theta_history = solution.y[:self.num_pendulums]
        self.omega_history = solution.y[self.num_pendulums:]
        
        # Calcula violações de causalidade
        self.causality_violation_history = []
        for i in range(len(self.time_history)):
            violations = self.check_causality_violation(
                self.theta_history[:, i], 
                self.omega_history[:, i]
            )
            self.causality_violation_history.append(violations)
        
        return solution

def plot_results(system):
    """Plota os resultados da simulação"""
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # Plot 1: Ângulos vs tempo
    for i in range(system.num_pendulums):
        axes[0,0].plot(system.time_history, system.theta_history[i], 
                      label=f'Pêndulo {i+1}', alpha=0.7)
    axes[0,0].set_xlabel('Tempo')
    axes[0,0].set_ylabel('Ângulo (rad)')
    axes[0,0].set_title('Ângulos dos Pêndulos vs Tempo')
    axes[0,0].legend()
    axes[0,0].grid(True)
    
    # Plot 2: Velocidades vs tempo
    for i in range(system.num_pendulums):
        axes[0,1].plot(system.time_history, system.omega_history[i], 
                      label=f'Pêndulo {i+1}', alpha=0.7)
    axes[0,1].set_xlabel('Tempo')
    axes[0,1].set_ylabel('Velocidade Angular (rad/s)')
    axes[0,1].set_title('Velocidades dos Pêndulos vs Tempo')
    axes[0,1].legend()
    axes[0,1].grid(True)
    
    # Plot 3: Violações de causalidade
    axes[1,0].plot(system.time_history, system.causality_violation_history, 'r-', linewidth=2)
    axes[1,0].set_xlabel('Tempo')
    axes[1,0].set_ylabel('Número de Violações de Causalidade')
    axes[1,0].set_title('Violações de Causalidade vs Tempo')
    axes[1,0].grid(True)
    
    # Plot 4: Velocidade máxima vs tempo
    max_velocities = [np.max(np.abs(system.omega_history[:, i])) for i in range(len(system.time_history))]
    axes[1,1].plot(system.time_history, max_velocities, 'g-', linewidth=2)
    axes[1,1].axhline(y=system.c, color='r', linestyle='--', label=f'c = {system.c}')
    axes[1,1].set_xlabel('Tempo')
    axes[1,1].set_ylabel('Velocidade Máxima (rad/s)')
    axes[1,1].set_title('Velocidade Máxima vs Tempo')
    axes[1,1].legend()
    axes[1,1].grid(True)
    
    plt.tight_layout()
    plt.show()

def create_animation(system):
    """Cria uma animação dos pêndulos em movimento"""
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Configuração do plot
    ax.set_xlim(-system.num_pendulums, system.num_pendulums)
    ax.set_ylim(-system.num_pendulums * 1.2, 0.5)
    ax.set_aspect('equal')
    ax.grid(True)
    
    # Inicializa os elementos do pêndulo
    pendulums = []
    for i in range(system.num_pendulums):
        pendulum, = ax.plot([], [], 'o-', lw=2, markersize=8)
        pendulums.append(pendulum)
    
    causality_text = ax.text(0.02, 0.95, '', transform=ax.transAxes, fontsize=12,
                           bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
    
    def animate(frame):
        frame_idx = min(frame, len(system.time_history)-1)
        
        for i in range(system.num_pendulums):
            x = i - (system.num_pendulums-1)/2  # Posição horizontal
            theta = system.theta_history[i, frame_idx]
            
            # Coordenadas do pêndulo
            x_pendulum = x + system.length * np.sin(theta)
            y_pendulum = -system.length * np.cos(theta)
            
            pendulums[i].set_data([x, x_pendulum], [0, y_pendulum])
        
        # Atualiza texto de violação de causalidade
        violations = system.causality_violation_history[frame_idx]
        causality_text.set_text(f'Tempo: {system.time_history[frame_idx]:.2f}s\n'
                              f'Viol. Causalidade: {violations}')
        
        return pendulums + [causality_text]
    
    ani = animation.FuncAnimation(fig, animate, frames=len(system.time_history), 
                                interval=50, blit=True, repeat=True)
    
    plt.title('Pêndulos Acoplados Relativísticos com Calor')
    plt.xlabel('Posição X')
    plt.ylabel('Posição Y')
    plt.show()
    
    return ani

# Parâmetros de simulação
def main():
    # Configuração do sistema
    num_pendulums = 5
    t_span = (0, 20)  # 20 segundos de simulação
    
    # Condições iniciais
    theta0 = np.zeros(num_pendulums)
    theta0[num_pendulums//2] = 0.5  # Perturbação inicial no pêndulo do meio
    omega0 = np.zeros(num_pendulums)
    y0 = np.concatenate([theta0, omega0])
    
    # Simulação sem calor
    print("Simulando sem calor...")
    system_no_heat = RelativisticCoupledPendulums(num_pendulums=num_pendulums, c=15.0)
    system_no_heat.simulate(t_span, y0, temperature=0.0)
    
    # Simulação com calor
    print("Simulando com calor...")
    system_with_heat = RelativisticCoupledPendulums(num_pendulums=num_pendulums, c=15.0)
    system_with_heat.simulate(t_span, y0, temperature=2.0)
    
    # Plot resultados sem calor
    print("Plotando resultados sem calor...")
    plot_results(system_no_heat)
    
    # Plot resultados com calor
    print("Plotando resultados com calor...")
    plot_results(system_with_heat)
    
    # Comparação direta das violações de causalidade
    plt.figure(figsize=(12, 6))
    plt.plot(system_no_heat.time_history, system_no_heat.causality_violation_history, 
             'b-', label='Sem Calor', linewidth=2)
    plt.plot(system_with_heat.time_history, system_with_heat.causality_violation_history, 
             'r-', label='Com Calor', linewidth=2)
    plt.xlabel('Tempo (s)')
    plt.ylabel('Violações de Causalidade')
    plt.title('Efeito do Calor nas Violações de Causalidade')
    plt.legend()
    plt.grid(True)
    plt.show()
    
    # Criar animação (opcional - pode ser lento)
    # print("Criando animação...")
    # create_animation(system_with_heat)

if __name__ == "__main__":
    main()
