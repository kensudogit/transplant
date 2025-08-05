       IDENTIFICATION DIVISION.
       PROGRAM-ID. ORGAN.
       AUTHOR. IBM COBOL DEVELOPER.
       DATE-WRITTEN. 2024-01-01.
       DATE-COMPILED. CURRENT-DATE.
       
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-3090.
       OBJECT-COMPUTER. IBM-3090.
       
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       
       *> 臓器情報の構造
       01  ORGAN-RECORD.
           05  ORGAN-ID          PIC X(10).
           05  DONOR-ID          PIC X(10).
           05  ORGAN-TYPE        PIC X(20).
           05  BLOOD-TYPE        PIC X(3).
           05  TISSUE-TYPE       PIC X(10).
           05  DONATION-DATE     PIC X(10).
           05  EXPIRY-DATE       PIC X(10).
           05  STATUS            PIC X(10).
           05  LOCATION          PIC X(50).
           05  MATCH-SCORE       PIC 9(3).
       
       *> 適合性チェック用変数
       01  COMPATIBILITY-RECORD.
           05  PATIENT-ID        PIC X(10).
           05  PATIENT-BLOOD     PIC X(3).
           05  PATIENT-TISSUE    PIC X(10).
           05  COMPATIBILITY     PIC X(1).
       
       *> 制御変数
       01  WS-EOF-FLAG          PIC X(1) VALUE 'N'.
       01  WS-RETURN-CODE       PIC 9(4) VALUE 0.
       01  WS-MESSAGE           PIC X(80).
       01  WS-MATCH-FOUND       PIC X(1) VALUE 'N'.
       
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
           DISPLAY '移植管理システム - 臓器管理'
           DISPLAY '============================'
           DISPLAY SPACE.
       
       PROCESS-MENU.
           PERFORM UNTIL WS-EOF-FLAG = 'Y'
               DISPLAY 'メニューを選択してください:'
               DISPLAY '1. 臓器登録'
               DISPLAY '2. 臓器検索'
               DISPLAY '3. 適合性チェック'
               DISPLAY '4. 臓器一覧表示'
               DISPLAY '5. 臓器ステータス更新'
               DISPLAY '6. 適合患者検索'
               DISPLAY '0. 終了'
               DISPLAY '選択: ' WITH NO ADVANCING
               ACCEPT WS-RETURN-CODE
               
               EVALUATE WS-RETURN-CODE
                   WHEN 1 PERFORM REGISTER-ORGAN
                   WHEN 2 PERFORM SEARCH-ORGAN
                   WHEN 3 PERFORM CHECK-COMPATIBILITY
                   WHEN 4 PERFORM LIST-ORGANS
                   WHEN 5 PERFORM UPDATE-ORGAN-STATUS
                   WHEN 6 PERFORM FIND-COMPATIBLE-PATIENTS
                   WHEN 0 MOVE 'Y' TO WS-EOF-FLAG
                   WHEN OTHER
                       DISPLAY '無効な選択です。'
               END-EVALUATE
               
               DISPLAY SPACE
           END-PERFORM.
       
       REGISTER-ORGAN.
           DISPLAY '臓器登録'
           DISPLAY '--------'
           DISPLAY '臓器ID: ' WITH NO ADVANCING
           ACCEPT ORGAN-ID
           DISPLAY 'ドナーID: ' WITH NO ADVANCING
           ACCEPT DONOR-ID
           DISPLAY '臓器タイプ: ' WITH NO ADVANCING
           ACCEPT ORGAN-TYPE
           DISPLAY '血液型: ' WITH NO ADVANCING
           ACCEPT BLOOD-TYPE
           DISPLAY '組織タイプ: ' WITH NO ADVANCING
           ACCEPT TISSUE-TYPE
           DISPLAY '提供日: ' WITH NO ADVANCING
           ACCEPT DONATION-DATE
           DISPLAY '有効期限: ' WITH NO ADVANCING
           ACCEPT EXPIRY-DATE
           DISPLAY '保管場所: ' WITH NO ADVANCING
           ACCEPT LOCATION
           
           MOVE 'AVAILABLE' TO STATUS
           MOVE 0 TO MATCH-SCORE
           
           PERFORM INSERT-ORGAN-DB
           DISPLAY '臓器登録が完了しました。'.
       
       SEARCH-ORGAN.
           DISPLAY '臓器検索'
           DISPLAY '--------'
           DISPLAY '臓器ID: ' WITH NO ADVANCING
           ACCEPT ORGAN-ID
           
           PERFORM SELECT-ORGAN-DB
           IF SQLCODE = 0
               DISPLAY '臓器情報:'
               DISPLAY '  ID: ' ORGAN-ID
               DISPLAY '  ドナーID: ' DONOR-ID
               DISPLAY '  タイプ: ' ORGAN-TYPE
               DISPLAY '  血液型: ' BLOOD-TYPE
               DISPLAY '  組織タイプ: ' TISSUE-TYPE
               DISPLAY '  提供日: ' DONATION-DATE
               DISPLAY '  有効期限: ' EXPIRY-DATE
               DISPLAY '  ステータス: ' STATUS
               DISPLAY '  保管場所: ' LOCATION
               DISPLAY '  適合スコア: ' MATCH-SCORE
           ELSE
               DISPLAY '臓器が見つかりません。'
           END-IF.
       
       CHECK-COMPATIBILITY.
           DISPLAY '適合性チェック'
           DISPLAY '--------------'
           DISPLAY '患者ID: ' WITH NO ADVANCING
           ACCEPT PATIENT-ID
           DISPLAY '臓器ID: ' WITH NO ADVANCING
           ACCEPT ORGAN-ID
           
           PERFORM GET-PATIENT-INFO
           PERFORM GET-ORGAN-INFO
           
           IF SQLCODE = 0
               PERFORM CALCULATE-COMPATIBILITY
               DISPLAY '適合性チェック結果:'
               DISPLAY '  患者ID: ' PATIENT-ID
               DISPLAY '  臓器ID: ' ORGAN-ID
               DISPLAY '  適合性: ' COMPATIBILITY
               DISPLAY '  適合スコア: ' MATCH-SCORE
           ELSE
               DISPLAY '情報の取得に失敗しました。'
           END-IF.
       
       LIST-ORGANS.
           DISPLAY '臓器一覧'
           DISPLAY '--------'
           PERFORM SELECT-ALL-ORGANS-DB.
       
       UPDATE-ORGAN-STATUS.
           DISPLAY '臓器ステータス更新'
           DISPLAY '----------------'
           DISPLAY '臓器ID: ' WITH NO ADVANCING
           ACCEPT ORGAN-ID
           
           PERFORM SELECT-ORGAN-DB
           IF SQLCODE = 0
               DISPLAY '現在のステータス: ' STATUS
               DISPLAY '新しいステータス (AVAILABLE/ASSIGNED/USED/EXPIRED): '
                       WITH NO ADVANCING
               ACCEPT STATUS
               
               PERFORM UPDATE-ORGAN-STATUS-DB
               DISPLAY 'ステータスが更新されました。'
           ELSE
               DISPLAY '臓器が見つかりません。'
           END-IF.
       
       FIND-COMPATIBLE-PATIENTS.
           DISPLAY '適合患者検索'
           DISPLAY '------------'
           DISPLAY '臓器ID: ' WITH NO ADVANCING
           ACCEPT ORGAN-ID
           
           PERFORM GET-ORGAN-INFO
           IF SQLCODE = 0
               PERFORM SEARCH-COMPATIBLE-PATIENTS
           ELSE
               DISPLAY '臓器情報の取得に失敗しました。'
           END-IF.
       
       GET-PATIENT-INFO.
           EXEC SQL
               SELECT BLOOD_TYPE, ORGAN_NEEDED
               INTO :PATIENT-BLOOD, :PATIENT-TISSUE
               FROM PATIENTS
               WHERE PATIENT_ID = :PATIENT-ID
           END-EXEC.
       
       GET-ORGAN-INFO.
           EXEC SQL
               SELECT BLOOD_TYPE, ORGAN_TYPE, TISSUE_TYPE
               INTO :BLOOD-TYPE, :ORGAN-TYPE, :TISSUE-TYPE
               FROM ORGANS
               WHERE ORGAN_ID = :ORGAN-ID
           END-EXEC.
       
       CALCULATE-COMPATIBILITY.
           *> 血液型適合性チェック
           IF PATIENT-BLOOD = BLOOD-TYPE
               MOVE 'Y' TO COMPATIBILITY
               MOVE 100 TO MATCH-SCORE
           ELSE
               *> 血液型の互換性チェック
               EVALUATE TRUE
                   WHEN (PATIENT-BLOOD = 'O' AND BLOOD-TYPE = 'A')
                   WHEN (PATIENT-BLOOD = 'O' AND BLOOD-TYPE = 'B')
                   WHEN (PATIENT-BLOOD = 'O' AND BLOOD-TYPE = 'AB')
                   WHEN (PATIENT-BLOOD = 'A' AND BLOOD-TYPE = 'AB')
                   WHEN (PATIENT-BLOOD = 'B' AND BLOOD-TYPE = 'AB')
                       MOVE 'P' TO COMPATIBILITY
                       MOVE 75 TO MATCH-SCORE
                   WHEN OTHER
                       MOVE 'N' TO COMPATIBILITY
                       MOVE 0 TO MATCH-SCORE
               END-EVALUATE
           END-IF
           
           *> 組織適合性の追加チェック
           IF PATIENT-TISSUE = TISSUE-TYPE
               ADD 25 TO MATCH-SCORE
           END-IF.
       
       SEARCH-COMPATIBLE-PATIENTS.
           DISPLAY '適合患者一覧:'
           DISPLAY '患者ID | 患者名 | 血液型 | 必要な臓器 | 適合スコア'
           DISPLAY '------------------------------------------------'
           
           EXEC SQL
               DECLARE COMPATIBLE_CURSOR CURSOR FOR
               SELECT P.PATIENT_ID, P.PATIENT_NAME, P.BLOOD_TYPE,
                      P.ORGAN_NEEDED
               FROM PATIENTS P
               WHERE P.STATUS = 'ACTIVE'
               AND P.ORGAN_NEEDED = :ORGAN-TYPE
               ORDER BY P.PRIORITY_LEVEL DESC, P.PATIENT_ID
           END-EXEC.
           
           EXEC SQL
               OPEN COMPATIBLE_CURSOR
           END-EXEC.
           
           PERFORM UNTIL SQLCODE NOT = 0
               EXEC SQL
                   FETCH COMPATIBLE_CURSOR
                   INTO :PATIENT-ID, :PATIENT-NAME, :PATIENT-BLOOD,
                        :PATIENT-TISSUE
               END-EXEC
               
               IF SQLCODE = 0
                   PERFORM CALCULATE-COMPATIBILITY
                   DISPLAY PATIENT-ID ' | ' PATIENT-NAME ' | ' 
                           PATIENT-BLOOD ' | ' PATIENT-TISSUE ' | '
                           MATCH-SCORE
               END-IF
           END-PERFORM.
           
           EXEC SQL
               CLOSE COMPATIBLE_CURSOR
           END-EXEC.
       
       INSERT-ORGAN-DB.
           EXEC SQL
               INSERT INTO ORGANS (
                   ORGAN_ID, DONOR_ID, ORGAN_TYPE, BLOOD_TYPE,
                   TISSUE_TYPE, DONATION_DATE, EXPIRY_DATE,
                   STATUS, LOCATION, MATCH_SCORE
               ) VALUES (
                   :ORGAN-ID, :DONOR-ID, :ORGAN-TYPE, :BLOOD-TYPE,
                   :TISSUE-TYPE, :DONATION-DATE, :EXPIRY-DATE,
                   :STATUS, :LOCATION, :MATCH-SCORE
               )
           END-EXEC.
       
       SELECT-ORGAN-DB.
           EXEC SQL
               SELECT DONOR_ID, ORGAN_TYPE, BLOOD_TYPE, TISSUE_TYPE,
                      DONATION_DATE, EXPIRY_DATE, STATUS, LOCATION,
                      MATCH_SCORE
               INTO :DONOR-ID, :ORGAN-TYPE, :BLOOD-TYPE, :TISSUE-TYPE,
                    :DONATION-DATE, :EXPIRY-DATE, :STATUS, :LOCATION,
                    :MATCH-SCORE
               FROM ORGANS
               WHERE ORGAN_ID = :ORGAN-ID
           END-EXEC.
       
       UPDATE-ORGAN-STATUS-DB.
           EXEC SQL
               UPDATE ORGANS
               SET STATUS = :STATUS
               WHERE ORGAN_ID = :ORGAN-ID
           END-EXEC.
       
       SELECT-ALL-ORGANS-DB.
           EXEC SQL
               DECLARE ORGAN_CURSOR CURSOR FOR
               SELECT ORGAN_ID, DONOR_ID, ORGAN_TYPE, BLOOD_TYPE,
                      STATUS, LOCATION, MATCH_SCORE
               FROM ORGANS
               ORDER BY ORGAN_ID
           END-EXEC.
           
           EXEC SQL
               OPEN ORGAN_CURSOR
           END-EXEC.
           
           PERFORM UNTIL SQLCODE NOT = 0
               EXEC SQL
                   FETCH ORGAN_CURSOR
                   INTO :ORGAN-ID, :DONOR-ID, :ORGAN-TYPE, :BLOOD-TYPE,
                        :STATUS, :LOCATION, :MATCH-SCORE
               END-EXEC
               
               IF SQLCODE = 0
                   DISPLAY ORGAN-ID ' | ' DONOR-ID ' | ' ORGAN-TYPE ' | '
                           BLOOD-TYPE ' | ' STATUS ' | ' LOCATION ' | '
                           MATCH-SCORE
               END-IF
           END-PERFORM.
           
           EXEC SQL
               CLOSE ORGAN_CURSOR
           END-EXEC.
       
       CLEANUP-PROGRAM.
           DISPLAY 'プログラムを終了します。'. 