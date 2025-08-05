package com.transplant.entity;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import org.springframework.data.annotation.CreatedDate;
import org.springframework.data.annotation.LastModifiedDate;
import org.springframework.data.jpa.domain.support.AuditingEntityListener;

import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 患者エンティティ
 * 
 * COBOLのPATIENT-RECORD構造に対応するJPAエンティティ
 * 
 * @author Transplant Development Team
 */
@Entity
@Table(name = "PATIENTS")
@EntityListeners(AuditingEntityListener.class)
public class Patient {

    @Id
    @Column(name = "PATIENT_ID", length = 10, nullable = false)
    @NotBlank(message = "患者IDは必須です")
    @Size(max = 10, message = "患者IDは10文字以内で入力してください")
    private String patientId;

    @Column(name = "PATIENT_NAME", length = 50, nullable = false)
    @NotBlank(message = "患者名は必須です")
    @Size(max = 50, message = "患者名は50文字以内で入力してください")
    private String patientName;

    @Column(name = "PATIENT_AGE", nullable = false)
    @NotNull(message = "年齢は必須です")
    @Min(value = 0, message = "年齢は0以上で入力してください")
    @Max(value = 150, message = "年齢は150以下で入力してください")
    private Integer patientAge;

    @Column(name = "PATIENT_GENDER", length = 1, nullable = false)
    @NotBlank(message = "性別は必須です")
    @Pattern(regexp = "[MF]", message = "性別はMまたはFで入力してください")
    private String patientGender;

    @Column(name = "BLOOD_TYPE", length = 3, nullable = false)
    @NotBlank(message = "血液型は必須です")
    @Pattern(regexp = "A\\+|A-|B\\+|B-|AB\\+|AB-|O\\+|O-", message = "有効な血液型を入力してください")
    private String bloodType;

    @Column(name = "ORGAN_NEEDED", length = 20, nullable = false)
    @NotBlank(message = "必要な臓器は必須です")
    @Size(max = 20, message = "必要な臓器は20文字以内で入力してください")
    private String organNeeded;

    @Column(name = "PRIORITY_LEVEL", nullable = false)
    @NotNull(message = "優先度は必須です")
    @Min(value = 1, message = "優先度は1以上で入力してください")
    @Max(value = 5, message = "優先度は5以下で入力してください")
    private Integer priorityLevel;

    @Column(name = "REGISTRATION_DATE", nullable = false)
    @NotNull(message = "登録日は必須です")
    private LocalDate registrationDate;

    @Column(name = "STATUS", length = 10, nullable = false)
    @NotBlank(message = "ステータスは必須です")
    @Size(max = 10, message = "ステータスは10文字以内で入力してください")
    private String status;

    @CreatedDate
    @Column(name = "CREATED_AT", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @LastModifiedDate
    @Column(name = "UPDATED_AT", nullable = false)
    private LocalDateTime updatedAt;

    /**
     * デフォルトコンストラクタ
     * JPAエンティティの要件
     */
    public Patient() {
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
    public Patient(String patientId, String patientName, Integer patientAge,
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

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return updatedAt;
    }

    public void setUpdatedAt(LocalDateTime updatedAt) {
        this.updatedAt = updatedAt;
    }

    @Override
    public String toString() {
        return "Patient{" +
                "patientId='" + patientId + '\'' +
                ", patientName='" + patientName + '\'' +
                ", patientAge=" + patientAge +
                ", patientGender='" + patientGender + '\'' +
                ", bloodType='" + bloodType + '\'' +
                ", organNeeded='" + organNeeded + '\'' +
                ", priorityLevel=" + priorityLevel +
                ", registrationDate=" + registrationDate +
                ", status='" + status + '\'' +
                ", createdAt=" + createdAt +
                ", updatedAt=" + updatedAt +
                '}';
    }

    @Override
    public boolean equals(Object o) {
        if (this == o)
            return true;
        if (o == null || getClass() != o.getClass())
            return false;
        Patient patient = (Patient) o;
        return patientId != null ? patientId.equals(patient.patientId) : patient.patientId == null;
    }

    @Override
    public int hashCode() {
        return patientId != null ? patientId.hashCode() : 0;
    }
}