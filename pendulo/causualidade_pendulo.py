import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

class RelativisticCoupledPendulums:
    def __init__(self, num_pendulums=5, length=1.0, mass=1.0, k=10.0, g=9.8, c=10.0):
        self.num_pendulums = num_pendulums
        self.length = length
        self.mass = mass
        self.k = k  # constante de acoplamento
        self.g = g
        self.c = c  # "velocidade da luz" no nosso sistema
        
        # Arrays para armazenar histórico
        self.time_history = []
        self.theta_history = []
        self.omega_history = []
        self.causality_violation_history = []
        
    def relativistic_gamma(self, v):
        """Fator gamma relativístico"""
        return 1.0 / np.sqrt(1.0 - (v/self.c)**2 + 1e-10)  # +1e-10 para evitar divisão por zero
    
    def equations_of_motion(self, t, y, temperature=0.0):
        """Equações do movimento com efeitos relativísticos e ruído térmico"""
        theta = y[:self.num_pendulums]
        omega = y[self.num_pendulums:]
        
        dtheta_dt = omega.copy()
        domega_dt = np.zeros(self.num_pendulums)
        
        # Ruído térmico (calor) - proporcional à temperatura
        thermal_noise = np.random.normal(0, temperature, self.num_pendulums)
        
        for i in range(self.num_pendulums):
            # Termo gravitacional
            gravitational_term = -(self.g / self.length) * np.sin(theta[i])
            
            # Termos de acoplamento com os vizinhos
            coupling_term = 0.0
            if i > 0:
                coupling_term += self.k * (theta[i-1] - theta[i])
            if i < self.num_pendulums - 1:
                coupling_term += self.k * (theta[i+1] - theta[i])
            coupling_term /= (self.mass * self.length**2)
            
            # Efeito relativístico (quando a velocidade é significativa)
            gamma = self.relativistic_gamma(self.length * abs(omega[i]))
            relativistic_correction = 1.0 / gamma
            
            domega_dt[i] = (gravitational_term + coupling_term) * relativistic_correction + thermal_noise[i]
        
        return np.concatenate([dtheta_dt, domega_dt])
    
    def check_causality_violation(self, theta, omega, dt=0.01):
        """Verifica violações de causalidade baseado na velocidade de propagação"""
        violations = 0
        
        for i in range(1, self.num_pendulums):
            # Diferença de fase entre pêndulos vizinhos
            phase_difference = abs(theta[i] - theta[i-1])
            
            # Velocidade de propagação estimada
            # Assumindo que a distância entre pêndulos é 1 unidade
            propagation_speed = phase_difference / dt if dt > 0 else 0
            
            if propagation_speed > self.c:
                violations += 1
                
        return violations
    
    def simulate(self, t_span, y0, temperature=0.0, dt=0.01):
        """Executa a simulação"""
        t_eval = np.arange(t_span[0], t_span[1], dt)
        
        def wrapped_equations(t, y):
            return self.equations_of_motion(t, y, temperature)
        
        solution = solve_ivp(wrapped_equations, t_span, y0, t_eval=t_eval, method='RK45', rtol=1e-6)
        
        # Armazena resultados
        self.time_history = solution.t
        self.theta_history = solution.y[:self.num_pendulums]
        self.omega_history = solution.y[self.num_pendulums:]
        
        # Calcula violações de causalidade
        self.causality_violation_history = []
        for i in range(len(self.time_history)):
            if i > 0:
                dt_actual = self.time_history[i] - self.time_history[i-1]
            else:
                dt_actual = dt
            violations = self.check_causality_violation(
                self.theta_history[:, i], 
                self.omega_history[:, i],
                dt_actual
            )
            self.causality_violation_history.append(violations)
        
        return solution

def plot_detailed_analysis(system, title_suffix=""):
    """Análise detalhada de cada pêndulo"""
    
    # Plot 1: Comportamento individual dos pêndulos
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    axes = axes.flatten()
    
    for i in range(system.num_pendulums):
        if i < len(axes):
            axes[i].plot(system.time_history, system.theta_history[i], 
                        label=f'Pêndulo {i+1}', linewidth=2)
            axes[i].set_xlabel('Tempo (s)')
            axes[i].set_ylabel('Ângulo (rad)')
            axes[i].set_title(f'Pêndulo {i+1} - Comportamento Temporal')
            axes[i].grid(True, alpha=0.3)
            axes[i].legend()
    
    # Último subplot para comparação
    axes[-1].clear()
    for i in range(system.num_pendulums):
        axes[-1].plot(system.time_history, system.theta_history[i], 
                     label=f'Pêndulo {i+1}', alpha=0.7)
    axes[-1].set_xlabel('Tempo (s)')
    axes[-1].set_ylabel('Ângulo (rad)')
    axes[-1].set_title('Todos os Pêndulos - Comparação')
    axes[-1].legend()
    axes[-1].grid(True, alpha=0.3)
    
    plt.suptitle(f'Análise Detalhada dos Pêndulos {title_suffix}', fontsize=16)
    plt.tight_layout()
    plt.show()
    
    # Plot 2: Análise de Fourier para entender as frequências
    plt.figure(figsize=(15, 10))
    
    for i in range(system.num_pendulums):
        plt.subplot(2, 3, i+1)
        
        # Transformada de Fourier
        signal = system.theta_history[i]
        n = len(signal)
        F = np.fft.fft(signal)
        freqs = np.fft.fftfreq(n, d=system.time_history[1]-system.time_history[0])
        
        # Apenas frequências positivas
        positive_freq_idx = freqs > 0
        freqs = freqs[positive_freq_idx]
        magnitude = np.abs(F[positive_freq_idx])
        
        plt.plot(freqs, magnitude, 'b-', linewidth=2)
        plt.xlabel('Frequência (Hz)')
        plt.ylabel('Magnitude')
        plt.title(f'Espectro do Pêndulo {i+1}')
        plt.grid(True, alpha=0.3)
        
        # Destacar picos principais
        if len(magnitude) > 0:
            main_freq = freqs[np.argmax(magnitude)]
            plt.axvline(x=main_freq, color='red', linestyle='--', 
                       label=f'Freq. principal: {main_freq:.2f} Hz')
            plt.legend()
    
    plt.suptitle(f'Análise Espectral - Frequências de Oscilação {title_suffix}', fontsize=16)
    plt.tight_layout()
    plt.show()

def compare_boundary_behavior():
    """Compara o comportamento dos pêndulos das extremidades vs do meio"""
    
    # Configuração do sistema
    num_pendulums = 7  # Mais pêndulos para melhor visualização
    t_span = (0, 30)
    
    # Condição inicial mais suave
    theta0 = np.zeros(num_pendulums)
    theta0[num_pendulums//2] = 0.3  # Perturbação no centro
    omega0 = np.zeros(num_pendulums)
    y0 = np.concatenate([theta0, omega0])
    
    print("Simulando sistema com 7 pêndulos...")
    system = RelativisticCoupledPendulums(num_pendulums=num_pendulums, k=8.0, c=20.0)
    system.simulate(t_span, y0, temperature=0.1)
    
    # Análise específica dos pêndulos
    plt.figure(figsize=(15, 5))
    
    # Pêndulos das extremidades
    plt.subplot(1, 3, 1)
    plt.plot(system.time_history, system.theta_history[0], 'r-', label='Primeiro Pêndulo', linewidth=2)
    plt.plot(system.time_history, system.theta_history[-1], 'b-', label='Último Pêndulo', linewidth=2)
    plt.xlabel('Tempo (s)')
    plt.ylabel('Ângulo (rad)')
    plt.title('Pêndulos das Extremidades')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Pêndulos do meio
    plt.subplot(1, 3, 2)
    middle_idx = num_pendulums // 2
    plt.plot(system.time_history, system.theta_history[middle_idx-1], 'g-', 
             label=f'Pêndulo {middle_idx}', linewidth=2)
    plt.plot(system.time_history, system.theta_history[middle_idx], 'purple', 
             label=f'Pêndulo {middle_idx+1}', linewidth=2)
    plt.xlabel('Tempo (s)')
    plt.ylabel('Ângulo (rad)')
    plt.title('Pêndulos do Centro')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Comparação de amplitudes
    plt.subplot(1, 3, 3)
    final_amplitudes = [np.max(np.abs(system.theta_history[i, -100:])) for i in range(num_pendulums)]
    plt.plot(range(1, num_pendulums+1), final_amplitudes, 'ko-', linewidth=2, markersize=8)
    plt.xlabel('Número do Pêndulo')
    plt.ylabel('Amplitude Final (rad)')
    plt.title('Amplitude ao Longo da Cadeia')
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    return system

# Simulação principal
def main():
    print("=== SIMULAÇÃO DE PÊNDULOS ACOPLADOS RELATIVÍSTICOS ===\n")
    
    # Sistema simples para demonstração
    num_pendulums = 5
    t_span = (0, 25)
    
    # Condições iniciais diferentes para melhor visualização
    theta0 = np.zeros(num_pendulums)
    theta0[2] = 0.4  # Perturbação no pêndulo do meio
    omega0 = np.zeros(num_pendulums)
    y0 = np.concatenate([theta0, omega0])
    
    print("1. Simulação sem calor...")
    system_no_heat = RelativisticCoupledPendulums(num_pendulums=num_pendulums, k=5.0, c=15.0)
    system_no_heat.simulate(t_span, y0, temperature=0.0)
    
    print("2. Simulação com calor moderado...")
    system_with_heat = RelativisticCoupledPendulums(num_pendulums=num_pendulums, k=5.0, c=15.0)
    system_with_heat.simulate(t_span, y0, temperature=0.5)
    
    # Plot comparativo
    plot_detailed_analysis(system_no_heat, "Sem Calor")
    plot_detailed_analysis(system_with_heat, "Com Calor")
    
    # Análise de comportamento de extremidades
    print("3. Análise detalhada do comportamento das extremidades...")
    larger_system = compare_boundary_behavior()
    
    # Explicação dos resultados
    print("\n=== EXPLICAÇÃO DO COMPORTAMENTO ===")
    print("O último pêndulo (e o primeiro) não oscilam como senoides puras porque:")
    print("1. Condições de contorno: Só têm um vizinho para interagir")
    print("2. Reflexões: Ondas que chegam nas extremidades refletem e interferem")
    print("3. Modos normais: Cada pêndulo vibra com combinação de frequências")
    print("4. Não-linearidades: Efeitos relativísticos e acoplamento criam harmônicos")
    print("5. Batimentos: Interferência entre diferentes modos de vibração")

if __name__ == "__main__":
    main()
