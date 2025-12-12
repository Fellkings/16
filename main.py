from typing import Tuple, Optional
from dataclasses import dataclass


@dataclass(frozen=True)
class CoffeeOrder:

    base: str
    size: str
    milk: str = "none"
    syrups: Tuple[str, ...] = ()
    sugar: int = 0
    iced: bool = False
    price: float = 0.0
    description: str = ""

    def __str__(self) -> str:
        return self.description if self.description else f"Coffee order: {self.price} руб."


class CoffeeOrderBuilder:

    VALID_BASES = {"espresso", "americano", "latte", "cappuccino"}
    VALID_SIZES = {"small", "medium", "large"}
    VALID_MILKS = {"none", "whole", "skim", "oat", "soy"}

    BASE_PRICES = {
        "espresso": 200,
        "americano": 250,
        "latte": 300,
        "cappuccino": 320
    }
    SIZE_MULTIPLIERS = {
        "small": 1.0,
        "medium": 1.2,
        "large": 1.4
    }
    MILK_PRICES = {
        "none": 0,
        "whole": 30,
        "skim": 30,
        "oat": 60,
        "soy": 50
    }
    SYRUP_PRICE = 40
    ICE_PRICE = 20

    MAX_SUGAR = 5
    MAX_SYRUPS = 4

    def __init__(self) -> None:
        self._base: Optional[str] = None
        self._size: Optional[str] = None
        self._milk: str = "none"
        self._syrups: set[str] = set()
        self._sugar: int = 0
        self._iced: bool = False

    def set_base(self, base: str) -> "CoffeeOrderBuilder":
        if base not in self.VALID_BASES:
            raise ValueError(f"Invalid base: {base}. Valid options: {self.VALID_BASES}")
        self._base = base
        return self

    def set_size(self, size: str) -> "CoffeeOrderBuilder":
        if size not in self.VALID_SIZES:
            raise ValueError(f"Invalid size: {size}. Valid options: {self.VALID_SIZES}")
        self._size = size
        return self

    def set_milk(self, milk: str) -> "CoffeeOrderBuilder":
        if milk not in self.VALID_MILKS:
            raise ValueError(f"Invalid milk: {milk}. Valid options: {self.VALID_MILKS}")
        self._milk = milk
        return self

    def add_syrup(self, name: str) -> "CoffeeOrderBuilder":
        if len(self._syrups) >= self.MAX_SYRUPS:
            raise ValueError(f"Cannot add more than {self.MAX_SYRUPS} syrups")
        self._syrups.add(name)
        return self

    def set_sugar(self, teaspoons: int) -> "CoffeeOrderBuilder":
        if not 0 <= teaspoons <= self.MAX_SUGAR:
            raise ValueError(f"Sugar must be between 0 and {self.MAX_SUGAR}")
        self._sugar = teaspoons
        return self

    def set_iced(self, iced: bool = True) -> "CoffeeOrderBuilder":
        self._iced = iced
        return self

    def clear_extras(self) -> "CoffeeOrderBuilder":
        self._milk = "none"
        self._syrups.clear()
        self._sugar = 0
        self._iced = False
        return self

    def _calculate_price(self) -> float:
        if self._base is None or self._size is None:
            raise ValueError("Base and size are required for price calculation")

        base_price = self.BASE_PRICES[self._base]
        size_multiplier = self.SIZE_MULTIPLIERS[self._size]
        
        price = base_price * size_multiplier
        
        price += self.MILK_PRICES[self._milk]
        price += len(self._syrups) * self.SYRUP_PRICE
        if self._iced:
            price += self.ICE_PRICE
        
        return price

    def _generate_description(self) -> str:
        if self._base is None or self._size is None:
            raise ValueError("Base and size are required for description")

        parts = [f"{self._size} {self._base}"]

        if self._milk != "none":
            parts.append(f"with {self._milk} milk")

        if self._syrups:
            syrup_list = ", ".join(sorted(self._syrups))
            parts.append(f"+{syrup_list}")

        if self._iced:
            parts.append("(iced)")

        if self._sugar > 0:
            parts.append(f"{self._sugar} tsp sugar")

        return " ".join(parts)

    def build(self) -> CoffeeOrder:
        if self._base is None:
            raise ValueError("Base is required")
        if self._size is None:
            raise ValueError("Size is required")

        price = self._calculate_price()
        description = self._generate_description()

        return CoffeeOrder(
            base=self._base,
            size=self._size,
            milk=self._milk,
            syrups=tuple(sorted(self._syrups)),
            sugar=self._sugar,
            iced=self._iced,
            price=price,
            description=description
        )


def test_basic_order():
    builder = CoffeeOrderBuilder()
    order = builder.set_base("latte").set_size("medium").build()
    
    assert order.base == "latte"
    assert order.size == "medium"
    assert order.milk == "none"
    assert order.syrups == ()
    assert order.sugar == 0
    assert order.iced is False
    assert order.price > 0
    assert "medium latte" in order.description
    print("✓ Базовый заказ: OK")

def test_full_order():
    builder = CoffeeOrderBuilder()
    order = (builder
             .set_base("cappuccino")
             .set_size("large")
             .set_milk("oat")
             .add_syrup("vanilla")
             .add_syrup("caramel")
             .set_sugar(2)
             .set_iced(True)
             .build())
    
    assert order.base == "cappuccino"
    assert order.size == "large"
    assert order.milk == "oat"
    assert len(order.syrups) == 2
    assert "vanilla" in order.syrups
    assert order.sugar == 2
    assert order.iced is True
    assert order.price > 300 
    print("✓ Полный заказ: OK")

def test_builder_reuse():
    builder = CoffeeOrderBuilder()
    
    order1 = builder.set_base("americano").set_size("small").set_sugar(1).build()

    order2 = builder.set_base("espresso").set_size("large").set_sugar(3).build()
    
    assert order1.base == "americano"
    assert order1.size == "small"
    assert order1.sugar == 1
    
    assert order2.base == "espresso"
    assert order2.size == "large"
    assert order2.sugar == 3
    
    assert order1.price != order2.price
    print("✓ Переиспользование строителя: OK")

def test_validation():
    try:
        builder = CoffeeOrderBuilder()
        builder.set_size("medium").build()
        assert False, "Should raise ValueError for missing base"
    except ValueError as e:
        assert "Base is required" in str(e)
    
    try:
        builder = CoffeeOrderBuilder()
        builder.set_base("latte").build()
        assert False, "Should raise ValueError for missing size"
    except ValueError as e:
        assert "Size is required" in str(e)
    
    try:
        builder = CoffeeOrderBuilder()
        builder.set_sugar(10)
        assert False, "Should raise ValueError for too much sugar"
    except ValueError as e:
        assert "must be between" in str(e)
    
    try:
        builder = CoffeeOrderBuilder()
        for i in range(5):
            builder.add_syrup(f"syrup{i}")
        assert False, "Should raise ValueError for too many syrups"
    except ValueError as e:
        assert "Cannot add more than" in str(e)
    
    try:
        builder = CoffeeOrderBuilder()
        builder.set_base("wrong_base")
        assert False, "Should raise ValueError for invalid base"
    except ValueError as e:
        assert "Invalid base" in str(e)
    
    try:
        builder = CoffeeOrderBuilder()
        builder.set_size("wrong_size")
        assert False, "Should raise ValueError for invalid size"
    except ValueError as e:
        assert "Invalid size" in str(e)
    
    try:
        builder = CoffeeOrderBuilder()
        builder.set_milk("wrong_milk")
        assert False, "Should raise ValueError for invalid milk"
    except ValueError as e:
        assert "Invalid milk" in str(e)
    
    print("✓ Валидация: OK")

def test_logic():
    builder = CoffeeOrderBuilder()
    order1 = (builder
              .set_base("latte")
              .set_size("medium")
              .add_syrup("vanilla")
              .add_syrup("vanilla") 
              .build())
    
    assert len(order1.syrups) == 1
    assert order1.syrups == ("vanilla",)
    
    builder2 = CoffeeOrderBuilder()
    order2 = (builder2
              .set_base("latte")
              .set_size("medium")
              .add_syrup("vanilla")
              .build())
    assert order1.price == order2.price
    
    builder3 = CoffeeOrderBuilder()
    order3_no_ice = (builder3
                     .set_base("latte")
                     .set_size("medium")
                     .build())
    
    builder3.set_iced(True)
    order3_ice = builder3.build()
    
    assert order3_ice.price > order3_no_ice.price
    assert order3_ice.price - order3_no_ice.price == CoffeeOrderBuilder.ICE_PRICE
    
    print("✓ Логические проверки: OK")

def test_clear_extras():
    builder = CoffeeOrderBuilder()
    
    order1 = (builder
              .set_base("latte")
              .set_size("medium")
              .set_milk("soy")
              .add_syrup("chocolate")
              .set_sugar(3)
              .set_iced(True)
              .build())
    
    order2 = (builder
              .clear_extras()
              .set_base("americano")
              .set_size("small")
              .build())
    
    assert order2.milk == "none"
    assert order2.syrups == ()
    assert order2.sugar == 0
    assert order2.iced is False
    print("✓ Очистка добавок: OK")

def test_price_calculation():
    builder = CoffeeOrderBuilder()
    order = builder.set_base("espresso").set_size("small").build()
    expected = 200 * 1.0  
    assert order.price == expected
    
    builder = CoffeeOrderBuilder()
    order = (builder
             .set_base("latte")
             .set_size("medium")
             .set_milk("oat")
             .add_syrup("vanilla")
             .build())
    
    base_price = 300 
    size_multiplier = 1.2 
    milk_price = 60  
    syrup_price = 40  
    
    expected = base_price * size_multiplier + milk_price + syrup_price
    assert order.price == expected
    print("✓ Расчет цены: OK")

def run_all_tests():
    print("Запуск тестов...\n")
    
    test_basic_order()
    test_full_order()
    test_builder_reuse()
    test_validation()
    test_logic()
    test_clear_extras()
    test_price_calculation()
    
    print("\n✅ Все тесты пройдены!")


if __name__ == "__main__":
    print("Пример оформления заказа:\n")
    
    builder = CoffeeOrderBuilder()
    
    coffee1 = builder.set_base("latte")\
        .set_size("large")\
        .set_milk("oat")\
        .add_syrup("vanilla")\
        .add_syrup("hazelnut")\
        .set_sugar(1)\
        .build()
    
    print(f"Заказ 1: {coffee1.description}")
    print(f"Цена: {coffee1.price} руб.\n")
    
    coffee2 = builder.clear_extras()\
        .set_base("americano")\
        .set_size("medium")\
        .set_iced(True)\
        .build()
    
    print(f"Заказ 2: {coffee2.description}")
    print(f"Цена: {coffee2.price} руб.\n")
    
    run_all_tests()