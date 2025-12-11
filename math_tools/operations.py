def poly_gf2_divide(dividend, divisor, degree):
    """
    Полиномиальное деление в GF(2) (деление побитово с XOR).
    dividend: делимое (число)
    divisor: делитель (число)
    degree: степень делителя минус 1 (количество бит)
    Возвращает остаток (число)
    """
    # Позиция старшего бита делителя
    divisor_msb = divisor.bit_length() - 1
    
    # Пока делимое >= делитель (по разрядности)
    while dividend.bit_length() > divisor.bit_length():
        # Сдвигаем делитель влево на нужное количество позиций
        shift = dividend.bit_length() - divisor.bit_length()
        # Выполняем XOR (вычитание в GF(2))
        dividend ^= (divisor << shift)
    
    # Остаток - это то, что осталось
    return dividend


def cyclic_encode(info_bits, k, n):
    """
    Кодирование циклическим кодом [n, k].
    info_bits: информационное слово (k бит)
    k: число информационных бит (11 для [15,11])
    n: общее число бит (15 для [15,11])
    Образующий полином: g(x) = x^4 + x + 1 (0b10011)
    """
    # Образующий полином g(x) = x^4 + x + 1
    # В двоичном виде: 10011 (разряд 4, 1, 0)
    generator_poly = 0b10011  # x^4 + x + 1
    
    # Сдвигаем информационное слово на (n-k) разрядов влево (умножаем на x^(n-k))
    # (n - k) = 15 - 11 = 4
    shifted_info = info_bits << (n - k)
    
    # Вычисляем остаток от деления shifted_info на generator_poly
    remainder = poly_gf2_divide(shifted_info, generator_poly, n - k)
    
    # Кодовое слово = shifted_info + remainder (конкатенация)
    # В информационных разрядах (старшие) + остаток в контрольных (младшие)
    encoded = shifted_info | remainder
    
    return encoded


def cyclic_decode(received_bits, n):
    """
    Декодирование циклическим кодом [n, k].
    Вычисляет синдром (остаток от деления на образующий полином).
    received_bits: полученное кодовое слово (n бит)
    n: общее число бит (15 для [15,11])
    Образующий полином: g(x) = x^4 + x + 1 (0b10011)
    Возвращает синдром (число)
    """
    # Образующий полином g(x) = x^4 + x + 1
    generator_poly = 0b10011  # x^4 + x + 1
    
    # Синдром = остаток от деления полученного слова на образующий полином
    syndrome = poly_gf2_divide(received_bits, generator_poly, n - 11)
    
    return syndrome


def get_hamming_control_bits_indices(n):
    """Возвращает список позиций контрольных бит (1, 2, 4, 8...) <= n"""
    indices = []
    i = 1
    while i <= n:
        indices.append(i)
        i *= 2
    return indices

def hamming_encode(data_int, k, n):
    """
    Кодирование кодом Хэмминга.
    data_int: информационное слово (число)
    k: число инфо бит
    n: общее число бит
    """
    # 1. Расставляем информационные биты по своим местам
    # Контрольные биты занимают позиции 1, 2, 4, 8...
    # Информационные занимают остальные (3, 5, 6, 7, 9...)
    encoded = 0
    control_indices = get_hamming_control_bits_indices(n)
    
    # Итератор по битам данных (справа налево, от младшего к старшему)
    data_bit_pos = 0 
    
    # Проходим по всем позициям кодового слова от 1 до n
    for i in range(1, n + 1):
        if i in control_indices:
            continue # Пропускаем места под контрольные биты
        
        # Берем бит из данных
        bit = (data_int >> data_bit_pos) & 1
        data_bit_pos += 1
        
        # Ставим его на позицию i (в числе бит i-1, т.к. индексация с 0)
        if bit:
            encoded |= (1 << (i - 1))
            
    # 2. Вычисляем значения контрольных бит
    # Значение контрольного бита P_j = XOR сумма битов на позициях, 
    # в двоичном представлении которых есть j
    for p in control_indices:
        # p - это позиция (1, 2, 4, 8). 
        parity = 0
        for i in range(1, n + 1):
            # Если на позиции i стоит 1 И эта позиция контролируется битом p
            if (encoded >> (i - 1)) & 1:
                # Проверка вхождения: i имеет бит p (побитовое И)
                if (i & p):
                    parity ^= 1
        
        # Если четность 1, выставляем контрольный бит
        if parity:
            encoded |= (1 << (p - 1))
            
    return encoded

def hamming_decode_correction(received_int, n):
    """
    Декодирование и исправление ошибки.
    Возвращает (исправленное_слово, синдром).
    """
    syndrome = 0
    
    # Вычисление синдрома: XOR позиций всех единичных битов
    for i in range(1, n + 1):
        bit = (received_int >> (i - 1)) & 1
        if bit:
            syndrome ^= i
            
    corrected_int = received_int
    
    # Если синдром != 0 и указывает на валидную позицию, инвертируем бит
    if 0 < syndrome <= n:
        # Инверсия бита на позиции syndrome (индекс syndrome-1)
        corrected_int ^= (1 << (syndrome - 1))
        
    return corrected_int, syndrome