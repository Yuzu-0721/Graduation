namespace DetectorApi.Models;

public class DetectResponse
{
    public bool Success { get; set; }
    public int ExitCode { get; set; }
    public string StdOut { get; set; } = string.Empty;
    public string StdErr { get; set; } = string.Empty;
    public string ExecutedCommand { get; set; } = string.Empty;
    public long DurationMs { get; set; }
}
