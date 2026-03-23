using System.ComponentModel.DataAnnotations;
using DetectorApi.Models;
using DetectorApi.Services;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddSingleton<DetectorRunner>();

var app = builder.Build();

app.MapGet("/health", () => Results.Ok(new { status = "ok", service = "detector-api" }));

app.MapPost("/rules/reload", () =>
{
    // Placeholder endpoint for future dynamic rule source reload.
    return Results.Ok(new { success = true, message = "Rule reload hook is ready." });
});

app.MapPost("/detect", async (DetectRequest request, DetectorRunner runner, CancellationToken cancellationToken) =>
{
    try
    {
        var context = new ValidationContext(request);
        Validator.ValidateObject(request, context, true);

        var result = await runner.RunAsync(request, cancellationToken);
        return Results.Ok(result);
    }
    catch (Exception ex)
    {
        return Results.Problem(
            title: "Detection request failed",
            detail: ex.Message,
            statusCode: StatusCodes.Status500InternalServerError);
    }
})
.WithName("DetectPaper");

app.Run();
