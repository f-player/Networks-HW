from math_tools.operations import cyclic_encode
import connection_tools.connection as connect

# stage 0 - input
conn, server_socket = connect.start_server()

# Вариант 11: 01011010001
bin_basic_polinom = 0b01011010001 
n = 15
k = 11

# stage 1 - encode (Cyclic [15, 11])
# Образующий полином: g(x) = x^4 + x + 1 = 0b10011
bin_encode_polinom = cyclic_encode(bin_basic_polinom, k, n)
print(f"Encoded vector (v): {bin(bin_encode_polinom)}")

# stage 2 - set error & send
# Перебираем все возможные вектора ошибок от 1 до 2^n - 1
# Для n=15 это 32767 итераций
conn.send(bin_encode_polinom.to_bytes(2, byteorder='big')) # Сначала отправляем эталон

for i in range(1, 2**n):
    # Накладываем ошибку (XOR)
    bin_wrong_polinom = bin_encode_polinom ^ i
    
    # Отправляем 2 байта (так как 15 бит не влезут в 1 байт)
    binary_data = bin_wrong_polinom.to_bytes(2, byteorder='big')
    conn.send(binary_data)

conn.send(b'END')
connect.connection_termination(conn)
connect.socket_termination(server_socket)