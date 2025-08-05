       IDENTIFICATION DIVISION.
       PROGRAM-ID. PATIENT.
       AUTHOR. IBM COBOL DEVELOPER.
       DATE-WRITTEN. 2024-01-01.
       DATE-COMPILED. CURRENT-DATE.
       
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-3090.
       OBJECT-COMPUTER. IBM-3090.
       
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       
       *> 患者情報の構造
       01  PATIENT-RECORD.
           05  PATIENT-ID        PIC X(10).
           05  PATIENT-NAME      PIC X(50).
           05  PATIENT-AGE       PIC 9(3).
           05  PATIENT-GENDER    PIC X(1).
           05  BLOOD-TYPE        PIC X(3).
           05  ORGAN-NEEDED      PIC X(20).
           05  PRIORITY-LEVEL    PIC 9(1).
           05  REGISTRATION-DATE PIC X(10).
           05  STATUS            PIC X(10).
       
       *> 画面制御用変数
       01  WS-EOF-FLAG          PIC X(1) VALUE 'N'.
       01  WS-RETURN-CODE       PIC 9(4) VALUE 0.
       01  WS-MESSAGE           PIC X(80).
       
       *> DB2関連
           EXEC SQL
               INCLUDE SQLCA
           END-EXEC.
       
       PROCEDURE DIVISION.
       
       MAIN-LOGIC.
           PERFORM INITIALIZE-PROGRAM
           PERFORM PROCESS-MENU
           PERFORM CLEANUP-PROGRAM
           STOP RUN.
       
       INITIALIZE-PROGRAM.
           DISPLAY '移植管理システム - 患者管理'
           DISPLAY '================================'
           DISPLAY SPACE.
       
       PROCESS-MENU.
           PERFORM UNTIL WS-EOF-FLAG = 'Y'
               DISPLAY 'メニューを選択してください:'
               DISPLAY '1. 患者登録'
               DISPLAY '2. 患者検索'
               DISPLAY '3. 患者情報更新'
               DISPLAY '4. 患者削除'
               DISPLAY '5. 患者一覧表示'
               DISPLAY '0. 終了'
               DISPLAY '選択: ' WITH NO ADVANCING
               ACCEPT WS-RETURN-CODE
               
               EVALUATE WS-RETURN-CODE
                   WHEN 1 PERFORM REGISTER-PATIENT
                   WHEN 2 PERFORM SEARCH-PATIENT
                   WHEN 3 PERFORM UPDATE-PATIENT
                   WHEN 4 PERFORM DELETE-PATIENT
                   WHEN 5 PERFORM LIST-PATIENTS
                   WHEN 0 MOVE 'Y' TO WS-EOF-FLAG
                   WHEN OTHER
                       DISPLAY '無効な選択です。'
               END-EVALUATE
               
               DISPLAY SPACE
           END-PERFORM.
       
       REGISTER-PATIENT.
           DISPLAY '患者登録'
           DISPLAY '--------'
           DISPLAY '患者ID: ' WITH NO ADVANCING
           ACCEPT PATIENT-ID
           DISPLAY '患者名: ' WITH NO ADVANCING
           ACCEPT PATIENT-NAME
           DISPLAY '年齢: ' WITH NO ADVANCING
           ACCEPT PATIENT-AGE
           DISPLAY '性別 (M/F): ' WITH NO ADVANCING
           ACCEPT PATIENT-GENDER
           DISPLAY '血液型: ' WITH NO ADVANCING
           ACCEPT BLOOD-TYPE
           DISPLAY '必要な臓器: ' WITH NO ADVANCING
           ACCEPT ORGAN-NEEDED
           DISPLAY '優先度 (1-5): ' WITH NO ADVANCING
           ACCEPT PRIORITY-LEVEL
           
           MOVE CURRENT-DATE TO REGISTRATION-DATE
           MOVE 'ACTIVE' TO STATUS
           
           PERFORM INSERT-PATIENT-DB
           DISPLAY '患者登録が完了しました。'.
       
       SEARCH-PATIENT.
           DISPLAY '患者検索'
           DISPLAY '--------'
           DISPLAY '患者ID: ' WITH NO ADVANCING
           ACCEPT PATIENT-ID
           
           PERFORM SELECT-PATIENT-DB
           IF SQLCODE = 0
               DISPLAY '患者情報:'
               DISPLAY '  ID: ' PATIENT-ID
               DISPLAY '  名前: ' PATIENT-NAME
               DISPLAY '  年齢: ' PATIENT-AGE
               DISPLAY '  性別: ' PATIENT-GENDER
               DISPLAY '  血液型: ' BLOOD-TYPE
               DISPLAY '  必要な臓器: ' ORGAN-NEEDED
               DISPLAY '  優先度: ' PRIORITY-LEVEL
               DISPLAY '  登録日: ' REGISTRATION-DATE
               DISPLAY '  ステータス: ' STATUS
           ELSE
               DISPLAY '患者が見つかりません。'
           END-IF.
       
       UPDATE-PATIENT.
           DISPLAY '患者情報更新'
           DISPLAY '------------'
           DISPLAY '患者ID: ' WITH NO ADVANCING
           ACCEPT PATIENT-ID
           
           PERFORM SELECT-PATIENT-DB
           IF SQLCODE = 0
               DISPLAY '現在の情報:'
               DISPLAY '  名前: ' PATIENT-NAME
               DISPLAY '  年齢: ' PATIENT-AGE
               DISPLAY '  性別: ' PATIENT-GENDER
               DISPLAY '  血液型: ' BLOOD-TYPE
               DISPLAY '  必要な臓器: ' ORGAN-NEEDED
               DISPLAY '  優先度: ' PRIORITY-LEVEL
               
               DISPLAY '新しい情報を入力してください:'
               DISPLAY '患者名: ' WITH NO ADVANCING
               ACCEPT PATIENT-NAME
               DISPLAY '年齢: ' WITH NO ADVANCING
               ACCEPT PATIENT-AGE
               DISPLAY '性別 (M/F): ' WITH NO ADVANCING
               ACCEPT PATIENT-GENDER
               DISPLAY '血液型: ' WITH NO ADVANCING
               ACCEPT BLOOD-TYPE
               DISPLAY '必要な臓器: ' WITH NO ADVANCING
               ACCEPT ORGAN-NEEDED
               DISPLAY '優先度 (1-5): ' WITH NO ADVANCING
               ACCEPT PRIORITY-LEVEL
               
               PERFORM UPDATE-PATIENT-DB
               DISPLAY '患者情報が更新されました。'
           ELSE
               DISPLAY '患者が見つかりません。'
           END-IF.
       
       DELETE-PATIENT.
           DISPLAY '患者削除'
           DISPLAY '--------'
           DISPLAY '患者ID: ' WITH NO ADVANCING
           ACCEPT PATIENT-ID
           
           DISPLAY '本当に削除しますか? (Y/N): ' WITH NO ADVANCING
           ACCEPT WS-MESSAGE
           
           IF WS-MESSAGE = 'Y' OR WS-MESSAGE = 'y'
               PERFORM DELETE-PATIENT-DB
               IF SQLCODE = 0
                   DISPLAY '患者が削除されました。'
               ELSE
                   DISPLAY '削除に失敗しました。'
               END-IF
           ELSE
               DISPLAY '削除をキャンセルしました。'
           END-IF.
       
       LIST-PATIENTS.
           DISPLAY '患者一覧'
           DISPLAY '--------'
           PERFORM SELECT-ALL-PATIENTS-DB.
       
       INSERT-PATIENT-DB.
           EXEC SQL
               INSERT INTO PATIENTS (
                   PATIENT_ID, PATIENT_NAME, PATIENT_AGE,
                   PATIENT_GENDER, BLOOD_TYPE, ORGAN_NEEDED,
                   PRIORITY_LEVEL, REGISTRATION_DATE, STATUS
               ) VALUES (
                   :PATIENT-ID, :PATIENT-NAME, :PATIENT-AGE,
                   :PATIENT-GENDER, :BLOOD-TYPE, :ORGAN-NEEDED,
                   :PRIORITY-LEVEL, :REGISTRATION-DATE, :STATUS
               )
           END-EXEC.
       
       SELECT-PATIENT-DB.
           EXEC SQL
               SELECT PATIENT_NAME, PATIENT_AGE, PATIENT_GENDER,
                      BLOOD_TYPE, ORGAN_NEEDED, PRIORITY_LEVEL,
                      REGISTRATION_DATE, STATUS
               INTO :PATIENT-NAME, :PATIENT-AGE, :PATIENT-GENDER,
                    :BLOOD-TYPE, :ORGAN-NEEDED, :PRIORITY-LEVEL,
                    :REGISTRATION-DATE, :STATUS
               FROM PATIENTS
               WHERE PATIENT_ID = :PATIENT-ID
           END-EXEC.
       
       UPDATE-PATIENT-DB.
           EXEC SQL
               UPDATE PATIENTS
               SET PATIENT_NAME = :PATIENT-NAME,
                   PATIENT_AGE = :PATIENT-AGE,
                   PATIENT_GENDER = :PATIENT-GENDER,
                   BLOOD_TYPE = :BLOOD-TYPE,
                   ORGAN_NEEDED = :ORGAN-NEEDED,
                   PRIORITY_LEVEL = :PRIORITY-LEVEL
               WHERE PATIENT_ID = :PATIENT-ID
           END-EXEC.
       
       DELETE-PATIENT-DB.
           EXEC SQL
               DELETE FROM PATIENTS
               WHERE PATIENT_ID = :PATIENT-ID
           END-EXEC.
       
       SELECT-ALL-PATIENTS-DB.
           EXEC SQL
               DECLARE PATIENT_CURSOR CURSOR FOR
               SELECT PATIENT_ID, PATIENT_NAME, PATIENT_AGE,
                      PATIENT_GENDER, BLOOD_TYPE, ORGAN_NEEDED,
                      PRIORITY_LEVEL, STATUS
               FROM PATIENTS
               ORDER BY PATIENT_ID
           END-EXEC.
           
           EXEC SQL
               OPEN PATIENT_CURSOR
           END-EXEC.
           
           PERFORM UNTIL SQLCODE NOT = 0
               EXEC SQL
                   FETCH PATIENT_CURSOR
                   INTO :PATIENT-ID, :PATIENT-NAME, :PATIENT-AGE,
                        :PATIENT-GENDER, :BLOOD-TYPE, :ORGAN-NEEDED,
                        :PRIORITY-LEVEL, :STATUS
               END-EXEC
               
               IF SQLCODE = 0
                   DISPLAY PATIENT-ID ' | ' PATIENT-NAME ' | ' 
                           PATIENT-AGE ' | ' PATIENT-GENDER ' | '
                           BLOOD-TYPE ' | ' ORGAN-NEEDED ' | '
                           PRIORITY-LEVEL ' | ' STATUS
               END-IF
           END-PERFORM.
           
           EXEC SQL
               CLOSE PATIENT_CURSOR
           END-EXEC.
       
       CLEANUP-PROGRAM.
           DISPLAY 'プログラムを終了します。'. 