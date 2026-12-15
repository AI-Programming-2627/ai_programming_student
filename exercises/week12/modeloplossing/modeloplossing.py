"""
Week 12: Q-learning (Taxi-v3 en CartPole)
===========================================

Opgeloste oefeningen van week 12 (zie opgave_week12.md):
1. Taxi-v3 met Q-learning
2. CartPole met discretisatie en epsilon-decay
"""

import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np

# =============== Oefening 1 en 2: gemeenschappelijke bouwblokken ===============


def choose_action(
    q_table: np.ndarray, state: int | tuple[int, ...], epsilon: float
) -> int:
    """Kies epsilon-greedy een actie op basis van de Q-tabel.

    Met kans `epsilon` wordt er geëxploreerd (willekeurige actie), anders wordt
    er geëxploiteerd (de actie met de hoogste Q-waarde in de huidige state).

    Parameters:
        q_table: De Q-tabel met een waarde per (state, actie).
        state: De huidige state (index bij discrete omgevingen, tuple bij
            gediscretiseerde observaties).
        epsilon: De kans op exploratie, in [0, 1].

    Returns:
        De gekozen actie-index (int in [0, q_table.shape[-1])).
    """
    if np.random.rand() < epsilon:
        return int(np.random.randint(q_table.shape[-1]))
    return int(np.argmax(q_table[state]))


def q_learning_update(
    q_table: np.ndarray,
    state: int | tuple[int, ...],
    action: int,
    reward: float,
    next_state: int | tuple[int, ...],
    alpha: float,
    gamma: float,
    done: bool,
) -> float:
    """Pas één Q-learning-update toe en geef de nieuwe Q-waarde terug.

    Formule: Q(s,a) = Q(s,a) + alpha * (r + gamma * max Q(s',a') - Q(s,a)).
    Bij een terminale stap (done) is het target enkel de reward.

    Parameters:
        q_table: De Q-tabel die in-place aangepast wordt.
        state: De state waarin de actie gekozen werd.
        action: De uitgevoerde actie.
        reward: De ontvangen reward.
        next_state: De state na de actie.
        alpha: De learning rate.
        gamma: De discountfactor.
        done: True als de episode na deze stap eindigt.

    Returns:
        De nieuwe Q-waarde voor (state, action).
    """
    if done:
        target = float(reward)
    else:
        target = float(reward) + gamma * float(np.max(q_table[next_state]))

    if isinstance(state, tuple):
        index = state + (action,)
    else:
        index = (state, action)
    q_table[index] += alpha * (target - q_table[index])
    return float(q_table[index])


# =============== Oefening 1: Taxi-v3 met Q-learning ===============


def train_taxi(
    episodes: int = 1000,
    learning_rate: float = 0.1,
    discount_factor: float = 0.9,
    epsilon: float = 0.1,
) -> list[float]:
    """Train een Q-learning-agent op de Taxi-v3 omgeving.

    Parameters:
        episodes: Het aantal trainingsepisodes.
        learning_rate: De learning rate (alpha).
        discount_factor: De discountfactor (gamma).
        epsilon: De vaste exploratiekans.

    Returns:
        Een lijst met de totale reward per episode.
    """
    env = gym.make("Taxi-v3")
    q_table = np.zeros([env.observation_space.n, env.action_space.n])
    rewards: list[float] = []

    for _ in range(episodes):
        state = env.reset()
        if isinstance(state, tuple):
            state = state[0]
        total_reward = 0.0

        for _step in range(99):
            action = choose_action(q_table, state, epsilon)
            new_state, reward, terminated, truncated, _info = env.step(action)
            q_learning_update(
                q_table,
                state,
                action,
                reward,
                new_state,
                learning_rate,
                discount_factor,
                terminated or truncated,
            )
            state = new_state
            total_reward += float(reward)
            if terminated or truncated:
                break

        rewards.append(total_reward)

    env.close()
    return rewards


def plot_rewards(rewards: list[float]) -> None:
    """Teken de totale reward per episode.

    Parameters:
        rewards: De reward per episode (uit train_taxi).
    """
    plt.plot(rewards)
    plt.xlabel("Episode")
    plt.ylabel("Reward")
    plt.show()


# =============== Oefening 2: CartPole met discretisatie ===============


def discretize_state(
    state: np.ndarray, state_bins: list[np.ndarray]
) -> tuple[int, ...]:
    """Zet een continue observatie om naar discrete indices.

    Elke dimensie wordt in de bijhorende bins ondergebracht met np.digitize.
    Waarden buiten de bin-grenzen worden geknipt naar de dichtstbijzijnde bin.

    Parameters:
        state: De continue observatie (één waarde per dimensie).
        state_bins: Per dimensie de grenzen van de discrete bins.

    Returns:
        Een tuple met per dimensie een int-index in [0, len(bins) - 1].
    """
    indices: list[int] = []
    for i in range(len(state)):
        index = int(np.digitize(state[i], state_bins[i]) - 1)
        index = max(0, min(index, len(state_bins[i]) - 1))
        indices.append(index)
    return tuple(indices)


def train_cartpole(episodes: int = 1000) -> np.ndarray:
    """Train een Q-learning-agent op CartPole-v1 met discretisatie.

    Exploreer startend met epsilon = 1.0 en laat epsilon per episode dalen
    met een factor 0.995 tot een minimum van 0.01.

    Parameters:
        episodes: Het aantal trainingsepisodes.

    Returns:
        De getrainde Q-tabel (vorm (10, 10, 10, 10, action_space.n)).
    """
    env = gym.make("CartPole-v1")
    num_bins = 10
    state_bins = [
        np.linspace(-4.8, 4.8, num_bins),      # positie x
        np.linspace(-4, 4, num_bins),          # snelheid x'
        np.linspace(-0.418, 0.418, num_bins),  # hoek theta
        np.linspace(-4, 4, num_bins),          # hoeksnelheid theta'
    ]
    q_table = np.zeros(
        tuple([num_bins] * len(state_bins)) + (env.action_space.n,)
    )

    alpha = 0.1
    gamma = 0.99
    epsilon = 1.0
    epsilon_decay = 0.995
    epsilon_min = 0.01

    for episode in range(episodes):
        state = env.reset()
        if isinstance(state, tuple):
            state = state[0]
        state = discretize_state(state, state_bins)
        done = False

        while not done:
            action = choose_action(q_table, state, epsilon)
            next_state, reward, terminated, truncated, _info = env.step(action)
            next_state = discretize_state(next_state, state_bins)
            q_learning_update(
                q_table,
                state,
                action,
                reward,
                next_state,
                alpha,
                gamma,
                terminated or truncated,
            )
            state = next_state
            done = terminated or truncated

        epsilon = max(epsilon * epsilon_decay, epsilon_min)
        if episode % 100 == 0:
            print(f"Episode {episode} done, epsilon = {epsilon:.3f}")

    env.close()
    return q_table


if __name__ == "__main__":
    taxi_rewards = train_taxi(episodes=1000)
    print(f"Gemiddelde reward (taxi): {np.mean(taxi_rewards):.2f}")
    plot_rewards(taxi_rewards)

    cartpole_q_table = train_cartpole(episodes=1000)
    print(f"CartPole Q-tabel-vorm: {cartpole_q_table.shape}")

