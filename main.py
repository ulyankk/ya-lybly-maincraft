import logging
from typing import List, Tuple
import numpy as np

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('transport_strategy.log', encoding='utf-16'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class TransportStrategy:
    """Класс для выбора оптимальной стратегии транспортного предприятия"""

    def __init__(self):
        """Инициализация исходных данных"""
        logger.info("Инициализация задачи выбора стратегии транспортного предприятия")

        # Стратегии предприятия (уровни провозных возможностей)
        self.strategies = {
            'A1': '10 тыс. т',
            'A2': '15 тыс. т',
            'A3': '20 тыс. т',
            'A4': '25 тыс. т'
        }

        # Состояния природы (фактический спрос)
        self.demand = {
            'П1': '10 тыс. т',
            'П2': '15 тыс. т',
            'П3': '20 тыс. т',
            'П4': '25 тыс. т'
        }

        # Матрица затрат (aij)
        self.cost_matrix = np.array([
            [6, 12, 20, 24],  # A1
            [9, 7, 9, 28],  # A2
            [23, 18, 15, 19],  # A3
            [27, 24, 21, 15]  # A4
        ])

        logger.info(f"Матрица затрат:\n{self.cost_matrix}")

    def print_strategy_info(self):
        """Вывод информации о стратегиях"""
        logger.info("ИНФОРМАЦИЯ О СТРАТЕГИЯХ:")

        for strategy, capacity in self.strategies.items():
            logger.info(f"{strategy}: подготовка мощностей на {capacity}")

        logger.info("\nСОСТОЯНИЯ СПРОСА:")
        for state, demand_val in self.demand.items():
            logger.info(f"{state}: спрос {demand_val}")


    def calculate_risk_matrix(self) -> np.ndarray:
        """
        Построение матрицы рисков
        rij = aij - bj, где bj = min aij по столбцам
        """
        logger.info("Построение матрицы рисков")

        # Находим минимальные затраты по каждому столбцу (состоянию спроса)
        bj = np.min(self.cost_matrix, axis=0)
        logger.info(f"Минимальные затраты по состояниям (bj): {bj}")

        # Строим матрицу рисков
        risk_matrix = self.cost_matrix - bj
        logger.info(f"Матрица рисков:\n{risk_matrix}")

        return risk_matrix

    def wald_criterion(self) -> Tuple[int, str]:
        """
        Критерий Вальда (минимаксный критерий)
        Для матрицы затрат используется минимакс
        """
        logger.info("КРИТЕРИЙ ВАЛЬДА")

        max_costs = []
        for i, strategy in enumerate(self.strategies.keys()):
            max_cost = np.max(self.cost_matrix[i])
            max_costs.append(max_cost)
            logger.info(f"{strategy}: максимальные затраты = {max_cost}")

        # Выбираем стратегию с минимальными из максимальных затрат
        optimal_value = min(max_costs)
        optimal_index = max_costs.index(optimal_value)
        optimal_strategy = list(self.strategies.keys())[optimal_index]

        logger.info(f"\nРезультат: W = min max aij = {optimal_value}")
        logger.info(f"Оптимальная стратегия: {optimal_strategy} (подготовка {self.strategies[optimal_strategy]})")

        return optimal_index, optimal_strategy

    def savage_criterion(self, risk_matrix: np.ndarray) -> Tuple[int, str]:
        """
        Критерий минимаксного риска Сэвиджа
        """
        logger.info("КРИТЕРИЙ СЭВИДЖА")

        max_risks = []
        for i, strategy in enumerate(self.strategies.keys()):
            max_risk = np.max(risk_matrix[i])
            max_risks.append(max_risk)
            logger.info(f"{strategy}: максимальный риск = {max_risk}")

        # Выбираем стратегию с минимальным максимальным риском
        optimal_value = min(max_risks)
        optimal_index = max_risks.index(optimal_value)
        optimal_strategy = list(self.strategies.keys())[optimal_index]

        logger.info(f"\nРезультат: S = min max rij = {optimal_value}")
        logger.info(f"Оптимальная стратегия: {optimal_strategy} (подготовка {self.strategies[optimal_strategy]})")

        return optimal_index, optimal_strategy

    def hurwicz_criterion_for_costs(self, p: float = 0.5) -> Tuple[int, str]:
        """
        Критерий пессимизма-оптимизма Гурвица для матрицы затрат
        HA = min { p * min aij + (1-p) * max aij }
        """
        logger.info(f"КРИТЕРИЙ ГУРВИЦА (для затрат, p = {p})")

        results = []
        for i, strategy in enumerate(self.strategies.keys()):
            min_cost = np.min(self.cost_matrix[i])
            max_cost = np.max(self.cost_matrix[i])
            weighted_value = p * min_cost + (1 - p) * max_cost
            results.append(weighted_value)

            logger.info(f"{strategy}: min = {min_cost}, max = {max_cost}")
            logger.info(f"    {p} * {min_cost} + {1 - p} * {max_cost} = {weighted_value:.2f}")

        # Выбираем стратегию с минимальным значением
        optimal_value = min(results)
        optimal_index = results.index(optimal_value)
        optimal_strategy = list(self.strategies.keys())[optimal_index]

        logger.info(f"\nРезультат: HA = min = {optimal_value:.2f}")
        logger.info(f"Оптимальная стратегия: {optimal_strategy} (подготовка {self.strategies[optimal_strategy]})")

        return optimal_index, optimal_strategy

    def hurwicz_criterion_for_risks(self, risk_matrix: np.ndarray, p: float = 0.5) -> Tuple[int, str]:
        """
        Критерий Гурвица для матрицы рисков
        HR = min { p * max rij + (1-p) * min rij }
        """
        logger.info(f"КРИТЕРИЙ ГУРВИЦА (для рисков, p = {p})")

        results = []
        for i, strategy in enumerate(self.strategies.keys()):
            min_risk = np.min(risk_matrix[i])
            max_risk = np.max(risk_matrix[i])
            weighted_value = p * max_risk + (1 - p) * min_risk
            results.append(weighted_value)

            logger.info(f"{strategy}: min риск = {min_risk}, max риск = {max_risk}")
            logger.info(f"    {p} * {max_risk} + {1 - p} * {min_risk} = {weighted_value:.2f}")

        # Выбираем стратегию с минимальным значением
        optimal_value = min(results)
        optimal_index = results.index(optimal_value)
        optimal_strategy = list(self.strategies.keys())[optimal_index]

        logger.info(f"\nРезультат: HR = min = {optimal_value:.2f}")
        logger.info(f"Оптимальная стратегия: {optimal_strategy} (подготовка {self.strategies[optimal_strategy]})")

        return optimal_index, optimal_strategy

    def analyze_all_criteria(self, p_hurwicz: float = 0.5):
        """
        Анализ по всем критериям и сравнение результатов
        """
        logger.info("АНАЛИЗ ВСЕХ КРИТЕРИЕВ")

        # Вывод исходной информации
        self.print_strategy_info()

        # Матрица рисков
        risk_matrix = self.calculate_risk_matrix()

        # Применяем критерии
        wald_idx, wald_str = self.wald_criterion()
        savage_idx, savage_str = self.savage_criterion(risk_matrix)
        hurwicz_costs_idx, hurwicz_costs_str = self.hurwicz_criterion_for_costs(p_hurwicz)
        hurwicz_risks_idx, hurwicz_risks_str = self.hurwicz_criterion_for_risks(risk_matrix, p_hurwicz)

        # Сравнительный анализ
        logger.info("СРАВНИТЕЛЬНЫЙ АНАЛИЗ РЕЗУЛЬТАТОВ")

        results = {
            'Вальда': wald_str,
            'Сэвиджа': savage_str,
            'Гурвица (затраты)': hurwicz_costs_str,
            'Гурвица (риски)': hurwicz_risks_str
        }

        for criterion, strategy in results.items():
            logger.info(f"Критерий {criterion}: стратегия {strategy} ({self.strategies[strategy]})")

        # Анализ частоты выбора стратегий
        strategy_counts = {}
        for strategy in results.values():
            strategy_counts[strategy] = strategy_counts.get(strategy, 0) + 1

        most_common = max(strategy_counts, key=strategy_counts.get)
        logger.info(f"\nНаиболее часто выбираемая стратегия: {most_common} ({self.strategies[most_common]})")

        return results


def main():
    """Основная функция программы"""
    try:
        logger.info("ЗАПУСК ПРОГРАММЫ ВЫБОРА СТРАТЕГИИ ТРАНСПОРТНОГО ПРЕДПРИЯТИЯ")

        # Создаем экземпляр класса
        transport = TransportStrategy()

        # Параметр Гурвица (можно менять от 0 до 1)
        p_hurwicz = 0.5  # Значение по умолчанию

        # Проводим анализ по всем критериям
        results = transport.analyze_all_criteria(p_hurwicz)

        logger.info("РАБОТА ПРОГРАММЫ ЗАВЕРШЕНА УСПЕШНО")


    except Exception as e:
        logger.error(f"Ошибка при выполнении программы: {str(e)}")
        raise


if __name__ == "__main__":
    main()