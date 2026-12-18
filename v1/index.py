import json, os, sys, math, datetime

ORDERS_DB = []
TOTAL_REVENUE = 0.0
DISCOUNT_LOG = {}


def process_all_orders(file_path, promo_codes=[], export_file="report.txt"):
    global TOTAL_REVENUE
    f = open(file_path, "r", encoding="utf-8")
    raw_data = f.read()
    f.close()

    lines = raw_data.split("\n")
    results = []

    for line in lines:
        if line.strip() == "":
            continue
        parts = line.split(";")
        if len(parts) < 5:
            print("Ошибка формата строки: " + line)
            continue

        order_id = parts[0]
        client_type = parts[1]
        weight = float(parts[2])
        distance = float(parts[3])
        tariff = parts[4]

        if weight <= 0 or distance <= 0:
            print("Неверные габариты для заказа %s" % order_id)
            continue

        base_cost = 0
        if tariff == "EXPRESS":
            if weight > 20:
                base_cost = 1500 + (weight - 20) * 85 + distance * 45
            else:
                base_cost = 1000 + weight * 50 + distance * 45
        elif tariff == "STANDARD":
            if weight > 20:
                base_cost = 700 + (weight - 20) * 40 + distance * 20
            else:
                base_cost = 400 + weight * 25 + distance * 20
        elif tariff == "ECONOMY":
            if distance > 100:
                base_cost = 250 + weight * 15 + distance * 10
            else:
                base_cost = 200 + weight * 15 + distance * 12
        elif tariff == "DRONE":
            if weight > 5:
                print("Дрон не везет больше 5 кг: %s" % order_id)
                continue
            base_cost = 2500 + distance * 90
        elif tariff == "NIGHT":
            base_cost = 1200 + weight * 60 + distance * 35
        else:
            print("Неизвестный тариф: " + tariff)
            continue

        discount = 0
        if client_type == "VIP":
            if base_cost > 5000:
                discount = base_cost * 0.20
            else:
                discount = base_cost * 0.15
        elif client_type == "PARTNER":
            discount = base_cost * 0.12
        elif client_type == "REGULAR":
            if base_cost > 3000:
                discount = base_cost * 0.05
        elif client_type == "NEW":
            discount = 100 if base_cost > 1000 else 0
        else:
            discount = 0

        if len(parts) > 5 and parts[5] != "":
            promo_codes.append(parts[5])
            if parts[5] == "SALE2026":
                discount += 300

        final_price = base_cost - discount
        if final_price < 150:
            final_price = 150

        tax = final_price * 0.12
        total_with_tax = round(final_price + tax, 2)

        TOTAL_REVENUE += total_with_tax
        record = {
            "id": order_id,
            "client": client_type,
            "tariff": tariff,
            "total": total_with_tax
        }
        ORDERS_DB.append(record)
        results.append(record)
        print("Заказ %s обработан. Итого: %.2f" % (order_id, total_with_tax))

    try:
        out = open(export_file, "w", encoding="utf-8")
        for r in results:
            out.write("ID: %s | Client: %s | Tariff: %s | Sum: %.2f\n" % (
                r["id"], r["client"], r["tariff"], r["total"]
            ))
        out.write("TOTAL REVENUE: %.2f\n" % TOTAL_REVENUE)
        out.close()
    except:
        print("Ошибка записи отчета")

    return results


def get_stats_and_print():
    vip_sum = 0
    reg_sum = 0
    for item in ORDERS_DB:
        if item["client"] == "VIP":
            vip_sum += item["total"]
        else:
            reg_sum += item["total"]
    print("VIP выручка: %.2f, Остальные: %.2f" % (vip_sum, reg_sum))
    if len(ORDERS_DB) > 0:
        avg = TOTAL_REVENUE / len(ORDERS_DB)
        print("Средний чек: %.2f" % avg)


def interactive_add():
    oid = input("Введите ID: ")
    ctype = input("Тип клиента: ")
    w = float(input("Вес: "))
    d = float(input("Дистанция: "))
    t = input("Тариф: ")
    f = open("orders.csv", "a", encoding="utf-8")
    f.write("%s;%s;%s;%s;%s\n" % (oid, ctype, w, d, t))
    f.close()


if __name__ == "__main__":
    sample = open("orders.csv", "w", encoding="utf-8")
    sample.write("ORD-1;VIP;10;15;EXPRESS;SALE2026\n")
    sample.write("ORD-2;REGULAR;25;50;STANDARD;\n")
    sample.write("ORD-3;NEW;3;10;DRONE;\n")
    sample.write("ORD-4;PARTNER;5;120;ECONOMY;\n")
    sample.write("ORD-5;VIP;12;30;NIGHT;\n")
    sample.close()

    process_all_orders("orders.csv")
    get_stats_and_print()