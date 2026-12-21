"""3. Formülü çöz ve kayıt değişikliğini aynı hasta üzerinde geri al.

Girdi dose_formulas.txt ve 1. adımın hasta ağacı. Çıktı postfix ifadeler,
hesaplanan değerler, hata konumları ve her ölçüm çıkarıldığındaki minimumdur.
"""

from random import Random

from veri_io import lines, write_rows


class FormulaError(ValueError):
    def __init__(self, position, message):
        self.position = position
        super().__init__(f"Konum {position} — {message}")


def check_parentheses(expression):
    # Açılışların yerini saklarız. Her kapanış en son açılanı eşler.
    opened = []
    for position, character in enumerate(expression, start=1):
        if character == "(":
            opened.append(position)
        elif character == ")":
            if not opened:
                raise FormulaError(position, "açılışı olmayan kapanış parantezi")
            opened.pop()
    if opened:
        raise FormulaError(opened[-1], "kapanışı olmayan açılış parantezi")


def _tokens(expression):
    start = 0
    while start < len(expression):
        character = expression[start]
        if character.isspace():
            start += 1
            continue
        end = start + 1
        if character.isalpha():
            while end < len(expression) and expression[end].isalnum():
                end += 1
        elif character.isdecimal() or character == ".":
            while end < len(expression) and (
                expression[end].isdecimal() or expression[end] == "."
            ):
                end += 1
        yield expression[start:end], start + 1
        start = end


PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2}
VARIABLES = ("weight", "age", "height")


def to_postfix(expression):
    check_parentheses(expression)
    output = []
    operators = []
    # Başlangıçta ve her işlem işaretinden sonra sayı, değişken veya '(' bekleriz.
    needs_operand = True

    for token, position in _tokens(expression):
        if token == "(" and needs_operand:
            operators.append(token)
        elif token == ")" and not needs_operand:
            # Parantezin içindeki işlemleri tamamla, açılışı yığından at.
            while operators[-1] != "(":
                output.append(operators.pop())
            operators.pop()
        elif token in PRECEDENCE and not needs_operand:
            # Eşit öncelikte eski işlem önce yapılır: 8 / 2 / 2.
            while operators and operators[-1] != "(":
                top = operators[-1]
                if PRECEDENCE[top] < PRECEDENCE[token]:
                    break
                output.append(operators.pop())
            operators.append(token)
            needs_operand = True
        elif needs_operand and (token in VARIABLES or _is_number(token)):
            output.append(token)
            needs_operand = False
        else:
            raise FormulaError(position, f"beklenmeyen öğe {token!r}")

    if needs_operand:
        raise FormulaError(len(expression) + 1, "sayı veya değişken bekleniyor")
    while operators:
        output.append(operators.pop())
    return output


def _is_number(token):
    digits = token.replace(".", "", 1)
    return digits.isdecimal()


def evaluate_postfix(tokens, variables, *, trace=None):
    values = []
    for token in tokens:
        if token not in PRECEDENCE:
            if token in VARIABLES:
                value = variables[token]
            else:
                value = float(token)
        else:
            if len(values) < 2:
                raise ValueError("postfix ifadede eksik operand")
            # En son giren değer sağ operanddır. Çıkarma ve bölmede sıra önemlidir.
            right = values.pop()
            left = values.pop()
            if token == "+":
                value = left + right
            elif token == "-":
                value = left - right
            elif token == "*":
                value = left * right
            else:
                value = left / right
        values.append(value)
        if trace is not None:
            # Kopya almazsak bütün adımlarda yığının son hali görünür.
            trace.append((token, values[:]))
    if len(values) != 1:
        raise ValueError("postfix ifade tek bir değer üretmeli")
    return values[0]


class UndoHistory:
    # Kimlik ağacın sırasını belirlediği için bu alanı yerinde değiştirmiyoruz.
    EDITABLE = ("first_name", "last_name", "birth_year", "blood_type", "allergy_mask")

    def __init__(self, registry):
        self.registry = registry
        self.changes = []

    def edit(self, patient_id, field, value):
        if field not in self.EDITABLE:
            raise ValueError("bu alan düzenlenemez")
        patient = self.registry.search_iterative(patient_id)
        if patient is None:
            raise KeyError(patient_id)
        # Örneğin field "first_name" ise hasta adını okuyup yazarız.
        old_value = getattr(patient, field)
        new_value = type(old_value)(value)
        if field == "allergy_mask" and not 0 <= new_value <= 255:
            raise ValueError("alerji maskesi 0–255 aralığında olmalı")
        # Geçmiş hep en fazla 10 kayıt tutar. İlk kayıt en eskisidir.
        if len(self.changes) == 10:
            self.changes.pop(0)
        self.changes.append((patient, field, old_value))
        setattr(patient, field, new_value)

    def undo(self):
        if not self.changes:
            return None
        # Son değişikliğin eski değerini doğrudan aynı hasta nesnesine geri yaz.
        patient, field, old_value = self.changes.pop()
        setattr(patient, field, old_value)
        return patient.patient_id, field, old_value


class ReadingNode:
    def __init__(self, value, minimum, previous):
        self.value = value
        self.minimum = minimum
        self.previous = previous


class MinStack:
    def __init__(self):
        self.top = None

    def push(self, value):
        # Her düğüm, kendisi dahil altındaki bütün okumaların minimumunu bilir.
        minimum = value
        if self.top is not None:
            minimum = min(value, self.top.minimum)
        self.top = ReadingNode(value, minimum, self.top)

    def pop(self):
        if self.top is None:
            raise IndexError("empty min stack")
        value = self.top.value
        # Önceki düğüm kendi minimumunu sakladığı için yığını yeniden taramayız.
        self.top = self.top.previous
        return value

    def get_min(self):
        if self.top is None:
            return None
        return self.top.minimum


def oxygen_demo(seed):
    readings = MinStack()
    rng = Random(seed)
    for _ in range(1000):
        readings.push(rng.randint(85, 100))
    for _ in range(1000):
        yield readings.pop(), readings.get_min()


def reverse_slice(text):
    return text[::-1]


def reverse_loop(text):
    characters = []
    for index in range(len(text) - 1, -1, -1):
        characters.append(text[index])
    return "".join(characters)


def reverse_stack(text):
    stack = []
    for character in text:
        stack.append(character)
    reversed_characters = []
    while stack:
        reversed_characters.append(stack.pop())
    return "".join(reversed_characters)



# Notebook örneği: formül, geri alma ve ölçüm yığını.

def calistir(veri, cikti, tree, seed, variables):
    formulas = []
    valid_count = 0
    for expression in lines(veri, "dose_formulas.txt"):
        try:
            postfix = to_postfix(expression)
            value = evaluate_postfix(postfix, variables)
            formulas.append((expression, " ".join(postfix), round(value, 4)))
            valid_count += 1
        except (FormulaError, ZeroDivisionError) as error:
            formulas.append((expression, "Reddedildi", str(error)))

    print("Geçerli formül:", valid_count, "| Hatalı formül:", len(formulas) - valid_count)
    for expression, postfix, value in formulas:
        if postfix != "Reddedildi":
            print(expression, "→", postfix, "→", value)
            break
    for expression, postfix, value in formulas:
        if postfix == "Reddedildi":
            print("Hata örneği:", expression, "→", value)
            break

    expression = "(weight - 5) * 4 / (age + 3)"
    trace = []
    print("Adım adım değer yığını:", expression)
    try:
        evaluate_postfix(to_postfix(expression), variables, trace=trace)
    except ZeroDivisionError:
        print("Bu değerlerle son işlemde sıfıra bölme oluştu.")
    for token, values in trace:
        print(f"  {token:>6} → {values}")

    patient = next(tree.in_order(), None)
    if patient is not None:
        history = UndoHistory(tree)
        first_name = patient.first_name
        history.edit(patient.patient_id, "first_name", "Deneme")
        edited_name = patient.first_name
        history.undo()
        print("Hasta adı:", first_name, "→", edited_name, "→", patient.first_name)
        print("Ters ad (dilim, döngü, yığın):",
              reverse_slice(first_name), reverse_loop(first_name), reverse_stack(first_name))

    readings = list(oxygen_demo(seed))
    print("İlk 3 (çıkarılan ölçüm, kalan minimum):", readings[:3])
    print(f"{len(readings)} pop işleminin tamamı 03-oksijen-minimumlari.csv dosyasında.")
    write_rows(f"{cikti}/03-formuller.csv", ("formul", "postfix", "sonuc"), formulas)
    write_rows(f"{cikti}/03-oksijen-minimumlari.csv", ("cikarilan", "kalan_minimum"), readings)
    return valid_count
