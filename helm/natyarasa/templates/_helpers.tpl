{{- define "natyarasa.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "natyarasa.fullname" -}}
{{- if .Values.fullnameOverride -}}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- $name := default .Chart.Name .Values.nameOverride -}}
{{- if contains $name .Release.Name -}}
{{- .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}
{{- end -}}

{{- define "natyarasa.labels" -}}
app.kubernetes.io/name: {{ include "natyarasa.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version | quote }}
{{- end -}}

{{- define "natyarasa.selectorLabels" -}}
app.kubernetes.io/name: {{ include "natyarasa.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}

{{- define "natyarasa.backendName" -}}
{{- printf "%s-backend" (include "natyarasa.fullname" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "natyarasa.frontendName" -}}
{{- printf "%s-frontend" (include "natyarasa.fullname" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "natyarasa.postgresName" -}}
{{- printf "%s-postgres" (include "natyarasa.fullname" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "natyarasa.configName" -}}
{{- printf "%s-config" (include "natyarasa.fullname" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "natyarasa.secretName" -}}
{{- if .Values.existingSecret.enabled -}}
{{- .Values.existingSecret.name -}}
{{- else -}}
{{- printf "%s-secrets" (include "natyarasa.fullname" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}

{{- define "natyarasa.databaseUrl" -}}
{{- if .Values.database.externalUrl -}}
{{- .Values.database.externalUrl -}}
{{- else -}}
{{- printf "postgresql+psycopg://%s:%s@%s:5432/%s" .Values.postgresql.username .Values.postgresql.password (include "natyarasa.postgresName" .) .Values.postgresql.database -}}
{{- end -}}
{{- end -}}
