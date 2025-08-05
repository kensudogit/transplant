package com.transplant.dto;

import com.fasterxml.jackson.annotation.JsonFormat;
import jakarta.validation.constraints.*;

import java.time.LocalDate;

/**
 * 患者DTO
 * 
 * APIリクエスト・レスポンス用のデータ転送オブジェクト
 * 
 * @author Transplant Development Team
 */
public class PatientDto {

    @NotBlank(message = "患者IDは必須です")
    @Size(max = 10, message = "患者IDは10文字以内で入力してください")
    private String patientId;

    @NotBlank(message = "患者名は必須です")
    @Size(max = 50, message = "患者名は50文字以内で入力してください")
    private String patientName;

    @NotNull(message = "年齢は必須です")
    @Min(value = 0, message = "年齢は0以上で入力してください")
    @Max(value = 150, message = "年齢は150以下で入力してください")
    private Integer patientAge;

    @NotBlank(message = "性別は必須です")
    @Pattern(regexp = "[MF]", message = "性別はMまたはFで入力してください")
    private String patientGender;

    @NotBlank(message = "血液型は必須です")
    @Pattern(regexp = "A\\+|A-|B\\+|B-|AB\\+|AB-|O\\+|O-", message = "有効な血液型を入力してください")
    private String bloodType;

    @NotBlank(message = "必要な臓器は必須です")
    @Size(max = 20, message = "必要な臓器は20文字以内で入力してください")
    private String organNeeded;

    @NotNull(message = "優先度は必須です")
    @Min(value = 1, message = "優先度は1以上で入力してください")
    @Max(value = 5, message = "優先度は5以下で入力してください")
    private Integer priorityLevel;

    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate registrationDate;

    @NotBlank(message = "ステータスは必須です")
    @Size(max = 10, message = "ステータスは10文字以内で入力してください")
    private String status;

    /**
     * デフォルトコンストラクタ
     * JSONシリアライゼーションの要件
     */
    public PatientDto() {
    }

    /**
     * 全引数コンストラクタ
     * 
     * @param patientId        患者ID
     * @param patientName      患者名
     * @param patientAge       年齢
     * @param patientGender    性別
     * @param bloodType        血液型
     * @param organNeeded      必要な臓器
     * @param priorityLevel    優先度
     * @param registrationDate 登録日
     * @param status           ステータス
     */
    public PatientDto(String patientId, String patientName, Integer patientAge,
            String patientGender, String bloodType, String organNeeded,
            Integer priorityLevel, LocalDate registrationDate, String status) {
        this.patientId = patientId;
        this.patientName = patientName;
        this.patientAge = patientAge;
        this.patientGender = patientGender;
        this.bloodType = bloodType;
        this.organNeeded = organNeeded;
        this.priorityLevel = priorityLevel;
        this.registrationDate = registrationDate;
        this.status = status;
    }

    // ==================== Getter and Setter methods ====================
    public String getPatientId() {
        return patientId;
    }

    public void setPatientId(String patientId) {
        this.patientId = patientId;
    }

    public String getPatientName() {
        return patientName;
    }

    public void setPatientName(String patientName) {
        this.patientName = patientName;
    }

    public Integer getPatientAge() {
        return patientAge;
    }

    public void setPatientAge(Integer patientAge) {
        this.patientAge = patientAge;
    }

    public String getPatientGender() {
        return patientGender;
    }

    public void setPatientGender(String patientGender) {
        this.patientGender = patientGender;
    }

    public String getBloodType() {
        return bloodType;
    }

    public void setBloodType(String bloodType) {
        this.bloodType = bloodType;
    }

    public String getOrganNeeded() {
        return organNeeded;
    }

    public void setOrganNeeded(String organNeeded) {
        this.organNeeded = organNeeded;
    }

    public Integer getPriorityLevel() {
        return priorityLevel;
    }

    public void setPriorityLevel(Integer priorityLevel) {
        this.priorityLevel = priorityLevel;
    }

    public LocalDate getRegistrationDate() {
        return registrationDate;
    }

    public void setRegistrationDate(LocalDate registrationDate) {
        this.registrationDate = registrationDate;
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    @Override
    public String toString() {
        return "PatientDto{" +
                "patientId='" + patientId + '\'' +
                ", patientName='" + patientName + '\'' +
                ", patientAge=" + patientAge +
                ", patientGender='" + patientGender + '\'' +
                ", bloodType='" + bloodType + '\'' +
                ", organNeeded='" + organNeeded + '\'' +
                ", priorityLevel=" + priorityLevel +
                ", registrationDate=" + registrationDate +
                ", status='" + status + '\'' +
                '}';
    }
}