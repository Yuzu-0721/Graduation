using System.ComponentModel.DataAnnotations;

namespace DetectorApi.Models;

public class DetectRequest
{
    [Required]
    public string FilePath { get; set; } = string.Empty;

    [Range(0, 1)]
    public int MasterType { get; set; } = 1;
}
