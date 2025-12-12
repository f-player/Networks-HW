package main

import (
	"fmt"
	"math/bits"
)

const n = 15 // Общая длина кода
const k = 11 // Длина информационного вектора
// Информационный вектор: 01011010001
const informationVector = 0b01011010001

// Порождающий полином g(x) = x^4 + x + 1 -> 10011 (в бинарном виде)
const generatorPoly = 0b10011

// polyMod выполняет деление полиномов в поле GF(2) (аналог CRC)
func polyMod(dividend uint64, divisor uint64) uint64 {
	if divisor == 0 {
		return 0
	}

	degDivisor := bits.Len64(divisor) - 1
	degDividend := bits.Len64(dividend) - 1

	for degDividend >= degDivisor {
		shift := degDividend - degDivisor
		dividend ^= (divisor << shift)
		degDividend = bits.Len64(dividend) - 1
	}

	return dividend
}

// Кодирование Циклическим кодом [15,11]
func encodeCyclic(data uint64) uint64 {
	r := n - k
	shiftedData := data << r
	remainder := polyMod(shiftedData, generatorPoly)
	codeword := shiftedData ^ remainder
	return codeword
}

// Получение синдрома
func getSyndrome(received uint64) uint64 {
	return polyMod(received, generatorPoly)
}

// Генерация всех векторов ошибок
func getErrorsByClasses() [][]uint64 {
	errorClasses := make([][]uint64, n+1)
	limit := uint64(1 << n)
	for i := uint64(1); i < limit; i++ {
		class := bits.OnesCount64(i)
		errorClasses[class] = append(errorClasses[class], i)
	}
	return errorClasses
}

func main() {
	fmt.Println("=== ВАРИАНТ 11 - ЦИКЛИЧЕСКИЙ КОД [15,11] ===")
	fmt.Printf("Информационный вектор (bin): %011b\n", informationVector)

	// --- ИСПРАВЛЕННАЯ СТРОКА НИЖЕ ---
	fmt.Printf("Порождающий полином g(x):    %b (x^4 + x + 1)\n", generatorPoly)

	fmt.Printf("Способность: обнаруживающая (Co)\n\n")

	// 1. Кодируем
	encoded := encodeCyclic(informationVector)
	fmt.Printf("Кодирование:\n")
	fmt.Printf("  Инфо-вектор (сдвинутый): %015b\n", informationVector<<(n-k))
	fmt.Printf("  Закодированное слово:    %015b\n", encoded)

	// Пример ошибки
	fmt.Printf("\n--- Пример работы (одиночная ошибка) ---\n")
	errorVectorExample := uint64(1 << 5)
	receivedExample := encoded ^ errorVectorExample
	syndromeExample := getSyndrome(receivedExample)

	fmt.Printf("  Вектор ошибки:           %015b\n", errorVectorExample)
	fmt.Printf("  Принятое слово:          %015b\n", receivedExample)
	fmt.Printf("  Синдром:                 %04b\n", syndromeExample)
	if syndromeExample != 0 {
		fmt.Println("  ✓ Ошибка обнаружена (синдром != 0)")
	} else {
		fmt.Println("  ✗ Ошибка НЕ обнаружена")
	}

	// 2. Расчет Co
	fmt.Printf("\nТаблица обнаруживающей способности (Co):\n")
	fmt.Printf("%-3s | %-15s | %-15s | %-8s | %s\n", "i", "Всего (Cin)", "Обнаружено (No)", "Co", "Примечание")
	fmt.Printf("------------------------------------------------------------------------------\n")

	errorClasses := getErrorsByClasses()
	totalDetectedGlobal := 0
	totalErrorsGlobal := 0

	for i := 1; i <= n; i++ {
		if len(errorClasses[i]) == 0 {
			continue
		}

		detectedCount := 0
		totalInClass := len(errorClasses[i])

		for _, errorVector := range errorClasses[i] {
			received := encoded ^ errorVector
			syn := getSyndrome(received)
			if syn != 0 {
				detectedCount++
			}
		}

		Co := float64(detectedCount) / float64(totalInClass)
		totalDetectedGlobal += detectedCount
		totalErrorsGlobal += totalInClass

		note := ""
		if Co == 1.0 {
			note = "Все обнаружены"
		} else if Co == 0.0 {
			note = "Ни одна не обнаружена"
		} else {
			note = fmt.Sprintf("Не обнаружено: %d", totalInClass-detectedCount)
		}

		fmt.Printf("%-3d | %-15d | %-15d | %-8.5f | %s\n",
			i, totalInClass, detectedCount, Co, note)
	}

	fmt.Printf("\n=== Итоговая статистика ===\n")
	fmt.Printf("Всего возможных векторов ошибок: %d\n", totalErrorsGlobal)
	fmt.Printf("Обнаружено ошибок: %d (%.4f%%)\n",
		totalDetectedGlobal, float64(totalDetectedGlobal)/float64(totalErrorsGlobal)*100)
	fmt.Printf("Не обнаружено (пропущено): %d\n", totalErrorsGlobal-totalDetectedGlobal)
}
