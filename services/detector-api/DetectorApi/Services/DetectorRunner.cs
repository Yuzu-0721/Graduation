using System.Diagnostics;
using System.Text;
using DetectorApi.Models;

namespace DetectorApi.Services;

public class DetectorRunner
{
    private readonly IConfiguration _configuration;
    private readonly ILogger<DetectorRunner> _logger;
    private readonly IWebHostEnvironment _environment;

    public DetectorRunner(
        IConfiguration configuration,
        ILogger<DetectorRunner> logger,
        IWebHostEnvironment environment)
    {
        _configuration = configuration;
        _logger = logger;
        _environment = environment;
    }

    public async Task<DetectResponse> RunAsync(DetectRequest request, CancellationToken cancellationToken)
    {
        var exePath = _configuration["Detector:ExecutablePath"];
        var workingDir = _configuration["Detector:WorkingDirectory"];
        var timeoutSeconds = int.TryParse(_configuration["Detector:TimeoutSeconds"], out var value) ? value : 300;

        if (string.IsNullOrWhiteSpace(exePath))
        {
            throw new InvalidOperationException("Detector:ExecutablePath is missing.");
        }

        var resolvedExePath = Path.IsPathRooted(exePath)
            ? exePath
            : Path.GetFullPath(Path.Combine(_environment.ContentRootPath, exePath));
        var resolvedWorkDir = string.IsNullOrWhiteSpace(workingDir)
            ? Path.GetDirectoryName(resolvedExePath)!
            : Path.IsPathRooted(workingDir)
                ? workingDir
                : Path.GetFullPath(Path.Combine(_environment.ContentRootPath, workingDir));

        if (!File.Exists(resolvedExePath))
        {
            throw new FileNotFoundException($"Detector executable not found: {resolvedExePath}");
        }

        if (!File.Exists(request.FilePath))
        {
            throw new FileNotFoundException($"Input file not found: {request.FilePath}");
        }

        var args = $"\"{request.FilePath}\" {request.MasterType}";

        Encoding.RegisterProvider(CodePagesEncodingProvider.Instance);
        var legacyConsoleEncoding = Encoding.GetEncoding("GB18030");

        var startInfo = new ProcessStartInfo
        {
            FileName = resolvedExePath,
            Arguments = args,
            WorkingDirectory = resolvedWorkDir,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true,
            StandardOutputEncoding = legacyConsoleEncoding,
            StandardErrorEncoding = legacyConsoleEncoding
        };

        using var process = new Process { StartInfo = startInfo };
        var stopwatch = Stopwatch.StartNew();

        _logger.LogInformation("Starting detector process: {Exe} {Args}", resolvedExePath, args);
        process.Start();

        var stdoutTask = process.StandardOutput.ReadToEndAsync(cancellationToken);
        var stderrTask = process.StandardError.ReadToEndAsync(cancellationToken);

        using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        timeoutCts.CancelAfter(TimeSpan.FromSeconds(timeoutSeconds));

        try
        {
            await process.WaitForExitAsync(timeoutCts.Token);
        }
        catch (OperationCanceledException)
        {
            if (!process.HasExited)
            {
                process.Kill(entireProcessTree: true);
            }

            throw new TimeoutException($"Detection timed out after {timeoutSeconds} seconds.");
        }

        stopwatch.Stop();

        var stdout = await stdoutTask;
        var stderr = await stderrTask;

        return new DetectResponse
        {
            Success = process.ExitCode == 0,
            ExitCode = process.ExitCode,
            StdOut = stdout,
            StdErr = stderr,
            ExecutedCommand = $"{resolvedExePath} {args}",
            DurationMs = stopwatch.ElapsedMilliseconds
        };
    }
}
