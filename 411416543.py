from collections import deque
from datetime import datetime, timedelta
import math


class SmartParkingLot:
    """智慧停車場系統：結合 2D 矩陣、Hash Table (dict) 與 collections.deque。"""

    def __init__(self, rows: int = 2, cols: int = 4, rate_per_hour: int = 30, grace_minutes: int = 15):
        self.rows = rows
        self.cols = cols
        self.rate_per_hour = rate_per_hour
        self.grace_minutes = grace_minutes

        # 1. 二維陣列（2D Matrix）：儲存車位狀態，None 代表空位
        self.parking_lot = [[None for _ in range(cols)] for _ in range(rows)]

        # 2. 雜湊表（Hash Table / dict）：plate -> {"slot": (r, c), "entry_time": datetime}
        self.parking_dict = {}

        # 3. 雙端佇列（collections.deque）：車位客滿時的等待隊列（FIFO）
        self.waiting_queue = deque()

        # 4. 擴充功能：進出紀錄與累計營收
        self.history = deque(maxlen=50)
        self.total_revenue = 0

    def find_empty_slot(self):
        """搜尋第一個空車位座標 (r, c)。"""
        for r in range(self.rows):
            for c in range(self.cols):
                if self.parking_lot[r][c] is None:
                    return (r, c)
        return None

    def is_in_lot(self, plate: str) -> bool:
        """利用 Hash Table 判斷車牌是否在場內，平均 O(1)。"""
        return plate in self.parking_dict

    def enter_lot(self, plate: str, entry_time: datetime | None = None):
        """偵測車牌入場 + 阻擋重複入場 + 客滿排隊。"""
        plate = plate.strip().upper()
        if not plate:
            print("[錯誤] 車牌不可為空。")
            return

        # 阻擋重複入場
        if self.is_in_lot(plate):
            slot = self.parking_dict[plate]["slot"]
            print(f"[阻擋重複入場] 車牌 {plate} 已停在車位 {slot}，無法重複入場。")
            return

        now = entry_time or datetime.now()
        slot = self.find_empty_slot()

        # 場內已滿 -> 加入 deque 等待
        if slot is None:
            if plate in self.waiting_queue:
                print(f"[阻擋重複排隊] 車牌 {plate} 已在等待佇列中。")
                return
            self.waiting_queue.append(plate)
            print(f"[車位已滿] 車牌 {plate} 加入等待佇列（目前排隊 {len(self.waiting_queue)} 輛）。")
            return

        r, c = slot
        self.parking_lot[r][c] = plate
        self.parking_dict[plate] = {"slot": (r, c), "entry_time": now}
        self.history.append(("IN", plate, (r, c), now))
        print(f"[OPEN 閘門開啟] 車牌 {plate} 入場，分配車位 ({r}, {c})，時間：{now.strftime('%Y-%m-%d %H:%M:%S')}")

    def calculate_fee(self, entry_time: datetime, exit_time: datetime):
        """計算停放分鐘數、計費小時數與應繳金額。"""
        elapsed = max(timedelta(0), exit_time - entry_time)
        total_minutes = math.ceil(elapsed.total_seconds() / 60)

        if total_minutes <= self.grace_minutes:
            billable_hours = 0
        else:
            billable_hours = math.ceil(total_minutes / 60)

        fee = billable_hours * self.rate_per_hour
        return total_minutes, billable_hours, fee

    def exit_lot(self, plate: str, exit_time: datetime | None = None):
        """偵測車牌出場 + 阻擋不在場車牌 + 結算時間與金額 + 自動遞補。"""
        plate = plate.strip().upper()
        if not plate:
            print("[錯誤] 車牌不可為空。")
            return

        # 阻擋不在場車牌出場
        if not self.is_in_lot(plate):
            print(f"[阻擋不在場出場] 查無車牌 {plate} 在場內，阻擋出場。")
            return

        record = self.parking_dict.pop(plate)
        r, c = record["slot"]
        entry_time = record["entry_time"]
        now = exit_time or datetime.now()

        total_minutes, billable_hours, fee = self.calculate_fee(entry_time, now)
        self.parking_lot[r][c] = None
        self.total_revenue += fee
        self.history.append(("OUT", plate, (r, c), now, fee))

        print("\n========== 出場結算明細 ==========")
        print(f"車牌號碼：{plate}")
        print(f"原停放車位：({r}, {c})")
        print(f"入場時間：{entry_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"出場時間：{now.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"停放時長：{total_minutes} 分鐘（計費 {billable_hours} 小時）")
        print(f"應繳金額：${fee} 元")
        print("==================================\n")

        # 若有等待車輛，從 deque 前端取出並自動遞補入場
        if self.waiting_queue:
            next_plate = self.waiting_queue.popleft()
            print(f"[自動遞補] 等待佇列首輛車 {next_plate} 準備入場...")
            self.enter_lot(next_plate, entry_time=now)

    def display_lot(self):
        """顯示 2D 車位矩陣、等待佇列與營收統計。"""
        print("\n--- 停車場 2D 車位狀態 ---")
        for r in range(self.rows):
            row_display = [
                f"[{r},{c}] {self.parking_lot[r][c] if self.parking_lot[r][c] else '空位'}"
                for c in range(self.cols)
            ]
            print(" | ".join(row_display))

        print(f"在場車輛數：{len(self.parking_dict)} / {self.rows * self.cols}")
        print(f"等待佇列 (deque)：{list(self.waiting_queue)}")
        print(f"累計營收：${self.total_revenue} 元")
        print("----------------------------\n")

    def display_history(self):
        """顯示最近進出紀錄。"""
        print("\n--- 最近進出紀錄 ---")
        if not self.history:
            print("尚無紀錄。")
        for item in self.history:
            print(item)
        print("--------------------\n")


def main():
    lot = SmartParkingLot(rows=2, cols=3, rate_per_hour=30, grace_minutes=0)

    while True:
        print("=== 智慧停車場系統 (115-1 資料結構期末專案) ===")
        print("1. 車牌入場")
        print("2. 車牌出場與結算")
        print("3. 查看 2D 車位與佇列狀態")
        print("4. 查看進出紀錄")
        print("5. 執行一鍵測試情境（Demo 用）")
        print("0. 離開系統")

        choice = input("請輸入選項 a: ").strip()

        if choice == "1":
            plate = input("請輸入車牌: ")
            lot.enter_lot(plate)
        elif choice == "2":
            plate = input("請輸入車牌: ")
            lot.exit_lot(plate)
        elif choice == "3":
            lot.display_lot()
        elif choice == "4":
            lot.display_history()
        elif choice == "5":
            base = datetime(2026, 12, 30, 10, 0, 0)
            lot.enter_lot("ABC-1234", base)
            lot.enter_lot("ABC-1234", base + timedelta(minutes=5))  # 重複入場阻擋
            lot.exit_lot("XYZ-9999", base + timedelta(hours=1))     # 不在場阻擋
            lot.exit_lot("ABC-1234", base + timedelta(hours=2, minutes=10))
            lot.display_lot()
        elif choice == "0":
            print("系統結束，感謝使用！")
            break
        else:
            print("[提示] 無效選項，請重新輸入。")


if __name__ == "__main__":
    main()