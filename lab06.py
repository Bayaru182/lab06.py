"""Лабораторная работа №6. Классы, состояние и интерфейс объекта.

Вариант 1. Замена компонента: replace_component(self, old, new) -> int.
"""

import sys

# ---------------------------------------------------------------------------
# 1. Подготовительный эксперимент: общий список
# ---------------------------------------------------------------------------


class DraftComputer:
    components: list[str] = []

    def __init__(self, name: str) -> None:
        self.name = name


class DraftComputerFixed:
    def __init__(self, name: str) -> None:
        self.name = name
        self.components: list[str] = []

    def add_component(self, component: str) -> None:
        self.components.append(component)


def experiment_shared_list() -> None:
    print("=== DraftComputer (общий список) ===")
    first = DraftComputer("Учебный ПК")
    second = DraftComputer("Сервер")
    first.components.append("SSD")
    print(first.components)
    print(second.components)
    print(first.components is second.components)

    print("=== DraftComputerFixed (личные списки) ===")
    f1 = DraftComputerFixed("Учебный ПК")
    f2 = DraftComputerFixed("Сервер")
    f1.components.append("SSD")
    print(f1.components)
    print(f2.components)
    print(f1.components is f2.components)

    alias = f1
    alias.components.append("GPU")
    print(f1.components)
    print(f2.components)
    print(alias is f1)


# ---------------------------------------------------------------------------
# 2. Практикум: экземпляр, метод и состояние
# ---------------------------------------------------------------------------


def experiment_methods_and_state() -> None:
    obj = DraftComputerFixed("Учебный ПК")
    obj2 = DraftComputerFixed("Сервер")

    obj.add_component("SSD")
    DraftComputerFixed.add_component(obj2, "SSD")
    print("наблюдение 1:", obj.components, obj2.components)

    print("наблюдение 2 __dict__:", obj.__dict__)
    obj.room = "204"  # type: ignore[attr-defined]
    print("room у obj:", obj.room)
    print("room у obj2:", hasattr(obj2, "room"))

    saved = obj.components
    obj.add_component("GPU")
    print("наблюдение 3 saved:", saved)
    saved.append("HDD")
    print("после прямой мутации:", obj.components)


# ---------------------------------------------------------------------------
# 3. Основной класс Computer (Вариант 1)
# ---------------------------------------------------------------------------


class Computer:
    """Учебная модель компьютера с явным интерфейсом и правилами состояния."""

    def __init__(self, name: str, memory_gb: int) -> None:
        self.name = self._validate_name(name)
        self._memory_gb = 0
        self.memory_gb = memory_gb
        self._components: list[str] = []

    @staticmethod
    def _validate_name(name: str) -> str:
        if not isinstance(name, str):
            raise TypeError("name должен быть строкой")
        cleaned = name.strip()
        if not cleaned:
            raise ValueError("name не может быть пустым")
        return cleaned

    @staticmethod
    def _validate_component(component: str) -> str:
        if not isinstance(component, str):
            raise TypeError("component должен быть строкой")
        cleaned = component.strip()
        if not cleaned:
            raise ValueError("component не может быть пустым")
        return cleaned

    @property
    def memory_gb(self) -> int:
        return self._memory_gb

    @memory_gb.setter
    def memory_gb(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("memory_gb должен быть целым числом")
        if value <= 0:
            raise ValueError("memory_gb должен быть положительным")
        self._memory_gb = value

    @property
    def components(self) -> tuple[str, ...]:
        return tuple(self._components)

    def add_component(self, component: str) -> None:
        cleaned = self._validate_component(component)
        self._components.append(cleaned)

    def replace_component(self, old: str, new: str) -> int:
        """Заменяет все точные вхождения old на new.

        Возвращает количество замен. Порядок и количество компонентов
        сохраняются. Если old и new совпадают после нормализации, список
        не меняется, но число совпадений возвращается.
        """
        old_c = self._validate_component(old)
        new_c = self._validate_component(new)
        count = 0
        for i, item in enumerate(self._components):
            if item == old_c:
                self._components[i] = new_c
                count += 1
        return count

    def __str__(self) -> str:
        return f"{self.name}: {self._memory_gb} ГБ, компонентов: {len(self._components)}"

    def __len__(self) -> int:
        return len(self._components)

    def __getitem__(self, index: int) -> str:
        if isinstance(index, bool) or not isinstance(index, int):
            raise TypeError("index должен быть целым числом")
        return self._components[index]


# ---------------------------------------------------------------------------
# 4. Десять тестовых сценариев
# ---------------------------------------------------------------------------


def _expect(exc_type: type[BaseException], func, *args, **kwargs) -> None:
    try:
        func(*args, **kwargs)
    except exc_type:
        return
    raise AssertionError(f"Ожидалось исключение {exc_type.__name__}")


def test_01_creation_and_normalization() -> None:
    pc = Computer("  Учебный ПК  ", 16)
    assert pc.name == "Учебный ПК"
    assert pc.memory_gb == 16
    assert pc.components == ()
    assert len(pc) == 0


def test_02_instance_independence() -> None:
    a = Computer("A", 8)
    b = Computer("B", 8)
    a.add_component("SSD")
    assert a.components == ("SSD",)
    assert b.components == ()


def test_03_add_and_snapshot() -> None:
    pc = Computer("PC", 16)
    saved = pc.components
    pc.add_component(" SSD ")
    pc.add_component("GPU")
    pc.add_component("SSD")
    assert pc.components == ("SSD", "GPU", "SSD")
    assert saved == ()


def test_04_str_len_index() -> None:
    pc = Computer("Учебный ПК", 16)
    pc.add_component("SSD")
    pc.add_component("GPU")
    assert str(pc) == "Учебный ПК: 16 ГБ, компонентов: 2"
    assert len(pc) == 2
    assert pc[0] == "SSD"
    assert pc[-1] == "GPU"
    _expect(IndexError, pc.__getitem__, 5)
    empty = Computer("E", 4)
    _expect(IndexError, empty.__getitem__, 0)


def test_05_memory_setter_ok() -> None:
    pc = Computer("PC", 16)
    pc.memory_gb = 32
    assert pc.memory_gb == 32


def test_06_memory_errors() -> None:
    pc = Computer("PC", 16)
    _expect(ValueError, setattr, pc, "memory_gb", 0)
    _expect(ValueError, setattr, pc, "memory_gb", -4)
    _expect(TypeError, setattr, pc, "memory_gb", "16")
    _expect(TypeError, setattr, pc, "memory_gb", True)
    assert pc.memory_gb == 16
    _expect(ValueError, Computer, "PC", 0)
    _expect(TypeError, Computer, "PC", True)


def test_07_string_errors() -> None:
    _expect(ValueError, Computer, "   ", 8)
    _expect(TypeError, Computer, 123, 8)
    pc = Computer("PC", 8)
    _expect(ValueError, pc.add_component, "   ")
    _expect(TypeError, pc.add_component, 42)
    assert pc.components == ()


def test_08_components_readonly() -> None:
    pc = Computer("PC", 8)
    pc.add_component("SSD")
    _expect(AttributeError, setattr, pc, "components", ("X",))
    assert pc.components == ("SSD",)


def test_09_variant_main_case() -> None:
    pc = Computer("Учебный ПК", 16)
    pc.add_component("HDD")
    pc.add_component("GPU")
    pc.add_component("HDD")
    assert pc.components == ("HDD", "GPU", "HDD")

    replaced = pc.replace_component("HDD", "SSD")

    assert pc.components == ("SSD", "GPU", "SSD")
    assert replaced == 2
    assert len(pc) == 3


def test_10_variant_edge_cases() -> None:
    empty = Computer("E", 4)
    assert empty.replace_component("HDD", "SSD") == 0
    assert empty.components == ()

    pc = Computer("PC", 8)
    pc.add_component("HDD 1 TB")
    pc.add_component("HDD")
    assert pc.replace_component(" HDD ", "SSD") == 1
    assert pc.components == ("HDD 1 TB", "SSD")

    pc2 = Computer("PC2", 8)
    pc2.add_component("SSD")
    pc2.add_component("SSD")
    assert pc2.replace_component("SSD", " SSD ") == 2
    assert pc2.components == ("SSD", "SSD")

    _expect(ValueError, pc2.replace_component, "SSD", "  ")
    _expect(TypeError, pc2.replace_component, "SSD", 5)
    _expect(ValueError, pc2.replace_component, "  ", "X")
    _expect(TypeError, pc2.replace_component, 5, "X")
    assert pc2.components == ("SSD", "SSD")


def run_tests() -> None:
    test_01_creation_and_normalization()
    test_02_instance_independence()
    test_03_add_and_snapshot()
    test_04_str_len_index()
    test_05_memory_setter_ok()
    test_06_memory_errors()
    test_07_string_errors()
    test_08_components_readonly()
    test_09_variant_main_case()
    test_10_variant_edge_cases()
    print("Все 10 тестов пройдены.")


# ---------------------------------------------------------------------------
# 5. Эксперимент с __slots__
# ---------------------------------------------------------------------------


class RegularPoint:
    def __init__(self) -> None:
        self.x = 0
        self.y = 0


class SlottedPoint:
    __slots__ = ("x", "y")

    def __init__(self) -> None:
        self.x = 0
        self.y = 0


def experiment_slots() -> None:
    r = RegularPoint()
    s = SlottedPoint()

    r.x = 5
    s.x = 5
    print("x изменён:", r.x, s.x)

    try:
        r.xx = 1  # type: ignore[attr-defined]
        print("Regular: xx добавлен")
    except AttributeError as e:
        print("Regular: AttributeError:", e)

    try:
        s.xx = 1  # type: ignore[attr-defined]
        print("Slotted: xx добавлен")
    except AttributeError as e:
        print("Slotted: AttributeError:", e)

    print("Regular __dict__:", r.__dict__)
    print("Slotted has __dict__:", hasattr(s, "__dict__"))

    r.x = "abc"  # type: ignore[assignment]
    s.x = "abc"  # type: ignore[assignment]
    print("x как строка:", r.x, s.x)

    print("getsizeof(Regular):", sys.getsizeof(r))
    print("getsizeof(Slotted):", sys.getsizeof(s))
    print("getsizeof(r.__dict__):", sys.getsizeof(r.__dict__))


if __name__ == "__main__":
    experiment_shared_list()
    experiment_methods_and_state()
    run_tests()
    experiment_slots()
