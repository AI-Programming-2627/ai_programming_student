"""
Week 11: Explore vs Exploit (epsilon-greedy en Gittins index)
==============================================================

Opgeloste oefeningen van week 11 (zie opgave_week11.md).
"""

import math

import matplotlib.pyplot as plt
import numpy as np

# =============== Oefening 1: Epsilon-greedy ===============


def epsilon_greedy(
    arms: int, epsilon: float, num_iterations: int
) -> tuple[list[float], np.ndarray]:
    """Simuleer een multi-armed bandit met het epsilon-greedy algoritme.

    Bij elke iteratie wordt met kans `epsilon` geëxploreerd (willekeurige arm)
    en met kans `1 - epsilon` geëxploiteerd (arm met de hoogste schatting).

    Parameters:
        arms: Het aantal bandits (arms).
        epsilon: De kans op exploratie, in [0, 1].
        num_iterations: Het aantal iteraties (keuzes).

    Returns:
        Een tuple (average_rewards, true_rewards):
        - average_rewards: het cumulatief gemiddelde van de reward per iteratie.
        - true_rewards: de verborgen echte gemiddelde reward per arm.
    """
    true_rewards = np.random.normal(0, 1, arms)
    estimated_rewards = np.zeros(arms)
    arm_counts = np.zeros(arms, dtype=int)
    total_reward = 0.0
    average_rewards: list[float] = []

    for i in range(num_iterations):
        if np.random.rand() < epsilon:
            selected_arm = int(np.random.randint(arms))
        else:
            selected_arm = int(np.argmax(estimated_rewards))
        reward = float(np.random.normal(true_rewards[selected_arm], 1))
        arm_counts[selected_arm] += 1
        estimated_rewards[selected_arm] += (
            reward - estimated_rewards[selected_arm]
        ) / arm_counts[selected_arm]
        total_reward += reward
        average_rewards.append(total_reward / (i + 1))

    return average_rewards, true_rewards


def plot_results(
    average_rewards: list[float], true_rewards: np.ndarray, selected_arm: int
) -> None:
    """Teken de gemiddelde reward per iteratie en de echte reward van een arm.

    Parameters:
        average_rewards: De gemiddelde reward per iteratie.
        true_rewards: De verborgen echte reward per arm.
        selected_arm: De arm waarvan de echte reward getoond wordt.
    """
    plt.plot(average_rewards, label="Gemiddelde Reward")
    plt.plot(
        np.full(len(average_rewards), true_rewards[selected_arm]),
        linestyle="--",
        label="True Reward (Gekozen)",
    )
    plt.xlabel("Iteratie")
    plt.ylabel("Reward")
    plt.legend()
    plt.show()


# =============== Oefening 2: Gittins index ===============


def calculate_gittins_index(
    n: int, X: float, t: int, gamma: float = 0.9
) -> float:
    """Bereken de Gittins index voor een arm.

    Een nooit geprobeerde arm (n = 0) krijgt een oneindige index zodat er
    altijd geëxploreerd wordt. Anders wordt er een exploratiebonus opgeteld
    bij het gemiddelde van de arm.

    Parameters:
        n: Het aantal keer dat de arm al geprobeerd is.
        X: De totale reward die de arm tot nu toe gaf.
        t: Het totaal aantal stappen tot nu toe.
        gamma: De discountfactor (standaard 0.9).

    Returns:
        De Gittins index van de arm.
    """
    if n == 0:
        return float("inf")
    exploration_term = math.sqrt((gamma * math.log(t)) / (2 * n))
    return X / n + exploration_term


class GittinsAgent:
    """Kiest telkens de arm met de hoogste Gittins index."""

    def __init__(self, num_arms: int) -> None:
        """Initialiseer de agent met `num_arms` ongeteste arms.

        Parameters:
            num_arms: Het aantal beschikbare arms.
        """
        self.num_arms = num_arms
        self.counts = [0] * num_arms
        self.rewards = [0.0] * num_arms
        self.t = 1

    def select_arm(self) -> int:
        """Kies de arm met de hoogste Gittins index.

        Returns:
            Het nummer van de gekozen arm (int in [0, num_arms)).
        """
        beste_arm = 0
        beste_index = -float("inf")
        for i in range(self.num_arms):
            index = calculate_gittins_index(self.counts[i], self.rewards[i], self.t)
            if index > beste_index:
                beste_index = index
                beste_arm = i
        return beste_arm

    def update(self, arm: int, reward: float) -> None:
        """Verwerk een gespeelde arm en de behaalde reward.

        Parameters:
            arm: Het nummer van de gespeelde arm.
            reward: De reward die de arm opleverde.
        """
        self.counts[arm] += 1
        self.rewards[arm] += reward
        self.t += 1


if __name__ == "__main__":
    avg_rew, true_rew = epsilon_greedy(arms=5, epsilon=0.1, num_iterations=1000)
    print(f"Gemiddelde reward na 1000 iteraties: {avg_rew[-1]:.3f}")
    print(f"Beste verborgen reward: {np.max(true_rew):.3f}")
    plot_results(avg_rew, true_rew, int(np.argmax(true_rew)))

    agent = GittinsAgent(num_arms=3)
    agent.update(0, 2.0)
    agent.update(0, 1.5)
    agent.update(1, 0.0)
    print(f"Gekozen arm: {agent.select_arm()}")
