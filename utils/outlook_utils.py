def outlook_task_send(xxxxxxxx, task_address, task_folder_name, send_outlook):
    # === Outlook起動 ===
    outlook = win32com.client.Dispatch("Outlook.Application")
    namespace = outlook.GetNamespace("MAPI")

    # === タスク内容 ===
    #subject = f"{date_mmdd} {item} {new[3]}"
    subject = f"{date_mmdd} {new[3]}"
    body = f"始期日: {date_c.date()}\n備考:\n{new[24]}"

    if send_outlook:
        task = tasks_folder.Items.Add()
        task.Subject = subject
        task.Body = body
        task.DueDate = date_c
        task.Save()

        print(f"✅ タスク追加: {subject} / 期限={date_c.date()}")
    else:
        print(f"[DRY RUN] {subject} / {new[24]}")


def outlook_calendar_send(xxxxxxxx, task_address, task_folder_name, send_outlook):
    subject = f"{mark}自賠 {row[23]}"

    body = str(row[23]) #if "メモ" in row and not pd.isna(row[23]) else ""   # 備考[X]

    if send_outlook:
        appt = calendar_folder.Items.Add()
        appt.Start = end
        appt.End = end
        appt.Subject = subject
        appt.Body = body
        appt.AllDayEvent = True
        # ✔計上ならカテゴリを「完了」に 
        if row[16] == "✔計上":
            appt.Categories = "完了"
        else:
            appt.Categories = ""

        appt.Save()
        print(f"✅ 追加 行{idx+1}: 件名='{subject}' 日付={start.date()}")
    else:
        print(f"[DRY RUN] {start.date()} 件名='{subject}' 本文='{body}'")
