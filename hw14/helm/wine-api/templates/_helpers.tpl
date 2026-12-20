{{- define "wine-api.name" -}}
{{- .Chart.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- define "wine-api.fullname" -}}
{{- printf "%s-%s" .Release.Name (include "wine-api.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- define "wine-api.labels" -}}
app.kubernetes.io/name: {{ include "wine-api.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}
